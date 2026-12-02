#include "zarc/config_store.h"
#include <stdio.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);return 1;}}while(0)
static bool map(void *ctx,const zarc_config *old,uint8_t *out,size_t cap,size_t *n){
 if(!ctx||old->schema!=1||old->length!=2||cap<3)return false;
 out[0]=2;out[1]=old->bytes[0];out[2]=old->bytes[1];*n=3;return true;
}
/* Simulated interruption of an ordinary byte-array configuration write.
 * No flash driver, boot image, authentication or physical timing is involved. */
static int interrupted_record_fixture(void){
 zarc_config_store base={0},staged,cut;zarc_config loaded;
 const uint8_t prior[]={7,8},next[]={9,10,11};
 size_t slot=0;
 CHECK(zarc_config_stage(&base,1,1,prior,sizeof prior,&slot)==ZARC_CONFIG_OK);
 CHECK(zarc_config_commit(&base,slot,1,1)==ZARC_CONFIG_OK);
 staged=base;
 CHECK(zarc_config_stage(&staged,1,2,next,sizeof next,&slot)==ZARC_CONFIG_OK);
 for(size_t n=0;n<ZARC_CONFIG_SLOT;++n){
  cut=base;
  /* The inactive slot begins uncommitted; replay only the written prefix. */
  memcpy(cut.slots[slot],staged.slots[slot],n);
  CHECK(zarc_config_load(&cut,1,&loaded)==ZARC_CONFIG_OK);
  CHECK(loaded.revision==1&&loaded.length==sizeof prior);
  CHECK(memcmp(loaded.bytes,prior,sizeof prior)==0);
 }
 CHECK(zarc_config_commit(&staged,slot,1,2)==ZARC_CONFIG_OK);
 CHECK(zarc_config_load(&staged,1,&loaded)==ZARC_CONFIG_OK);
 CHECK(loaded.revision==2&&loaded.length==sizeof next);
 CHECK(memcmp(loaded.bytes,next,sizeof next)==0);
 /* A newly committed incompatible schema must not be silently presented
  * as an older compatible record. */
 CHECK(zarc_config_stage(&staged,2,3,next,sizeof next,&slot)==ZARC_CONFIG_OK);
 CHECK(zarc_config_load(&staged,1,&loaded)==ZARC_CONFIG_OK&&loaded.revision==2);
 CHECK(zarc_config_commit(&staged,slot,2,3)==ZARC_CONFIG_OK);
 CHECK(zarc_config_load(&staged,1,&loaded)==ZARC_CONFIG_UNAVAILABLE);
 CHECK(zarc_config_load(&staged,2,&loaded)==ZARC_CONFIG_OK&&loaded.revision==3);
 return 0;
}
int main(void){
 CHECK(interrupted_record_fixture()==0);
 zarc_config_store store={0},before;zarc_config config;zarc_config_migration ticket;
 size_t slot;const uint8_t old[]={7,8},bad[]={1,2,3};
 CHECK(zarc_config_stage(&store,1,1,old,sizeof old,&slot)==ZARC_CONFIG_OK);
 CHECK(zarc_config_commit(&store,slot,1,1)==ZARC_CONFIG_OK);
 before=store;
 CHECK(zarc_config_prepare_migration(&store,1,2,2,false,map,&store,&ticket)==ZARC_CONFIG_UNAVAILABLE);
 CHECK(memcmp(&before,&store,sizeof store)==0);
 CHECK(zarc_config_prepare_migration(&store,1,2,2,true,map,NULL,&ticket)==ZARC_CONFIG_INVALID);
 CHECK(memcmp(&before,&store,sizeof store)==0);
 CHECK(zarc_config_prepare_migration(&store,1,2,2,true,map,&store,&ticket)==ZARC_CONFIG_OK);
 CHECK(zarc_config_load(&store,1,&config)==ZARC_CONFIG_OK&&config.revision==1);
 CHECK(zarc_config_stage(&store,2,2,bad,sizeof bad,&slot)==ZARC_CONFIG_OK);
 CHECK(zarc_config_commit_migration(&store,&ticket)==ZARC_CONFIG_CONFLICT);
 CHECK(zarc_config_prepare_migration(&store,1,2,2,true,map,&store,&ticket)==ZARC_CONFIG_OK);
 CHECK(zarc_config_commit_migration(&store,&ticket)==ZARC_CONFIG_OK);
 CHECK(zarc_config_commit_migration(&store,&ticket)==ZARC_CONFIG_OK);
 CHECK(zarc_config_load(&store,1,&config)==ZARC_CONFIG_UNAVAILABLE);
 CHECK(zarc_config_load(&store,2,&config)==ZARC_CONFIG_OK&&config.length==3&&config.bytes[1]==7);
 puts("Explicit configuration migration and stale-ticket contracts passed");return 0;
}
