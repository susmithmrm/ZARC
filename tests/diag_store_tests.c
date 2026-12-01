#include "zarc/diag_store.h"
#include <stdio.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);return 1;}}while(0)
static int ordering_policy(void){
 zarc_diagnostics d={0},restored={0};uint64_t revision=0;
 zarc_fault a={.version=ZARC_DIAG_VERSION,.code=1,.service=1,.epoch=1,
  .generation=10,.timestamp=100,.quality=ZARC_DIAG_FAULT,.severity=ZARC_DIAG_ERROR};
 zarc_fault b=a;b.service=2;b.generation=1;b.timestamp=2;
 uint8_t bytes[ZARC_DIAG_STORE_SIZE];
 CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_STORED);
 /* Different identities may use incomparable clocks or arrive late. */
 CHECK(zarc_diag_record(&d,&b)==ZARC_DIAG_STORED);
 a.timestamp=101;CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_COALESCED);
 a.timestamp=100;a.generation=11;
 CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_INVALID);
 a.timestamp=102;a.generation=9;
 CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_INVALID);
 CHECK(d.records[0].timestamp==101&&d.records[0].generation==10&&d.records[0].occurrences==2);
 CHECK(d.count==2&&d.rejected==0&&!d.critical_overflow);
 /* Independent nondecreasing coordinates allow same-tick generation
  * advancement and a later occurrence in the same generation. */
 a.timestamp=101;a.generation=11;
 CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_COALESCED);
 a.timestamp=102;
 CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_COALESCED);
 a.epoch=2;a.timestamp=0;a.generation=0;
 CHECK(zarc_diag_record(&d,&a)==ZARC_DIAG_STORED);
 CHECK(zarc_diag_store_encode(&d,1,bytes,sizeof bytes));
 CHECK(zarc_diag_store_decode(bytes,sizeof bytes,&restored,&revision)&&revision==1);
 CHECK(restored.count==3&&restored.records[0].timestamp==102&&
  restored.records[0].generation==11&&restored.records[0].occurrences==4&&
  restored.records[1].timestamp==2&&restored.records[2].epoch==2);
 /* The restored identity retains its own ordering watermark. */
 a.epoch=1;a.timestamp=101;a.generation=11;
 CHECK(zarc_diag_record(&restored,&a)==ZARC_DIAG_INVALID);
 CHECK(restored.records[0].occurrences==4&&restored.records[0].timestamp==102);
 restored.records[0].occurrences=UINT32_MAX;
 a.timestamp=103;
 CHECK(zarc_diag_record(&restored,&a)==ZARC_DIAG_COALESCED);
 CHECK(restored.records[0].occurrences==UINT32_MAX);
 return 0;
}
int main(void){
 CHECK(ordering_policy()==0);
 zarc_diagnostics d={0},recovered={0};uint64_t rev=0;
 zarc_fault f={.version=1,.code=1,.service=2,.epoch=3,.timestamp=4,.generation=5,.correlation=6,
 .config_digest=7,.build_digest=8,.quality=ZARC_DIAG_FAULT,.severity=ZARC_DIAG_CRITICAL};
 uint8_t bytes[ZARC_DIAG_STORE_SIZE],again[ZARC_DIAG_STORE_SIZE];
 CHECK(zarc_diag_record(&d,&f)==ZARC_DIAG_STORED);
 ++f.timestamp;CHECK(zarc_diag_record(&d,&f)==ZARC_DIAG_COALESCED);
 for(uint32_t i=2;i<=ZARC_FAULT_LIMIT;++i){f.code=i;CHECK(zarc_diag_record(&d,&f)==ZARC_DIAG_STORED);}
 f.code=99;CHECK(zarc_diag_record(&d,&f)==ZARC_DIAG_FULL&&d.critical_overflow);
 CHECK(zarc_diag_store_encode(&d,12,bytes,sizeof bytes));
 CHECK(zarc_diag_store_decode(bytes,sizeof bytes,&recovered,&rev)&&rev==12);
 CHECK(recovered.count==ZARC_FAULT_LIMIT&&recovered.critical_overflow&&recovered.rejected==1);
 CHECK(recovered.records[0].occurrences==2&&recovered.records[0].timestamp==5);
 CHECK(zarc_diag_store_encode(&recovered,rev,again,sizeof again)&&memcmp(bytes,again,sizeof bytes)==0);
 CHECK(!zarc_diag_store_decode(bytes,sizeof bytes-1,&recovered,&rev));
 bytes[50]^=1;CHECK(!zarc_diag_store_decode(bytes,sizeof bytes,&recovered,&rev));
 CHECK(rev==12&&recovered.records[0].occurrences==2);
 puts("Diagnostic journal serialized retention and corruption contracts passed");return 0;
}
