#include "zarc/runtime_wire.h"
#include "zarc/update_journal.h"
#include "loopback.h"
#include "lab_wire.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>
typedef struct {
 bool pending;uint64_t due,sequence;zarc_controller_effect effect;zarc_value observed;
} virtual_device;
static bool scope(void *ctx,uint64_t principal,uint8_t op,uint32_t id){
 (void)ctx;(void)op;(void)id;return principal==1; /* isolated lab only */
}
static bool reply(zarc_runtime *r,virtual_device *d,zarc_socket peer,const zarc_frame *q,uint64_t now){
 zarc_frame result;zarc_controller_effect effect;
 const zarc_wire_peer p={.principal=1,.age_known=true,.allow=scope};
 /* Preserve the old zero-length status query in this lab adapter only. */
 zarc_frame normalized=*q;
 if(q->operation==ZARC_OP_REQUEST_STATUS&&q->length==0){
  normalized.length=8;lab_put(normalized.payload,8,q->request_id);
 }
 if(!zarc_runtime_dispatch(r,&p,&normalized,now,!d->pending,&result,&effect))return false;
 if(effect.emitted){d->pending=true;d->due=now+200u;d->effect=effect;}
 return zarc_net_send(peer,&result);
}
/* Offline synthetic provider: a single serialized logical millisecond clock.
 * No socket setup, native hardware access, wall clock or new dependencies. */
static int virtual_replay(void){
 zarc_runtime r={0};
 const zarc_runtime_config config={.endpoint={1,10000},.period=50,.deadline=50,
  .health_limit=2000,.max_validity=5000};
 virtual_device device={.observed=ZARC_OFF};
 if(!zarc_runtime_init(&r,&config,1,0))return 1;
 for(uint64_t now=0;now<=700;now+=50){
  if(device.pending&&now>=device.due){
   if(now>=device.effect.deadline)return 1;
   device.observed=device.effect.desired;
   if(!zarc_runtime_release(&r,&device.effect,now))return 1;
   device.pending=false;
  }
  /* A single missing synthetic measurement exercises recovery on the next release. */
  const bool present=now!=350;
  if(present)++device.sequence;
  if(!zarc_runtime_step(&r,now,present,device.sequence,now,device.observed)||
     r.healthy!=present)return 1;
  if(now==0||now==450){
   if(device.pending||zarc_runtime_local(&r,now==0?ZARC_ON:ZARC_OFF,
      true,now,500,true,&device.effect)!=ZARC_CONN_ACCEPTED||!device.effect.emitted)return 1;
   device.pending=true;device.due=now+200u;
  }
  zarc_observation o;uint64_t cursor;
  if(!zarc_observation_barrier(&r.observations,1,&o,&cursor))return 1;
  if((now==200&&o.value!=ZARC_ON)||(now==650&&o.value!=ZARC_OFF)||
     (now==350&&o.ready))return 1;
  if(printf("{\"provenance\":\"virtual_lab_only\",\"timebase\":\"logical_ms\","
     "\"tick\":%" PRIu64 ",\"boot\":%" PRIu64 ",\"sequence\":%" PRIu64
     ",\"capability\":%" PRIu32 ",\"value\":%u,\"quality\":%u,"
     "\"ready\":%s,\"generation\":%" PRIu64 ",\"sample_tick\":%" PRIu64
     ",\"source_sequence\":%" PRIu64 "}\n",
     now,o.boot,cursor,o.id,(unsigned)o.value,(unsigned)o.quality,
     o.ready?"true":"false",o.generation,o.sample_tick,o.source_sequence)<0)return 1;
 }
 if(device.pending||!zarc_runtime_stop(&r,701,710))return 1;
 return fflush(stdout)==0?0:1;
}
/* Offline deployment fixture. Identities and boot confirmation are explicit
 * simulator inputs, not verified firmware, physical storage or boot trust. */
static bool persist_update(zarc_config_store *store,const zarc_update *u,uint64_t revision){
 size_t slot;
 return zarc_update_journal_stage(store,revision,u,&slot)==ZARC_CONFIG_OK&&
        zarc_update_journal_commit(store,slot,revision)==ZARC_CONFIG_OK;
}
static int virtual_deployment(void){
 const zarc_update_policy policy={1,1,1,1};
 const zarc_image previous={11,1,1,1,1},candidate={12,2,1,1,1};
 zarc_config_store store={0};
 zarc_update update,recovered;uint64_t revision,tick;size_t slot;
 const zarc_runtime_config config={.endpoint={1,100},.period=10,.deadline=8,
  .health_limit=30,.max_validity=50,.update_status_max_age=20};
 zarc_runtime runtime={0};
 if(!zarc_update_init(&update,&policy,&previous,true)||
    !persist_update(&store,&update,1)||
    zarc_update_stage(&update,&candidate,true,true,true)!=ZARC_UPDATE_OK||
    !persist_update(&store,&update,2)||
    zarc_update_trial_request(&update,true)!=ZARC_UPDATE_OK||
    !persist_update(&store,&update,3))return 1;
 /* Reboot scenario: prior confirmed identity remains a valid rollback. */
 if(zarc_update_journal_load(&store,&policy,&recovered,&revision)!=ZARC_CONFIG_OK||
    revision!=3||zarc_update_recover_boot(&recovered,&previous,true,true)!=ZARC_UPDATE_OK||
    recovered.active.image_id!=previous.image_id||recovered.phase!=ZARC_UPDATE_ACTIVE)return 1;
 /* The actual simulated trial observation is supplied separately. */
 if(zarc_update_journal_load(&store,&policy,&recovered,&revision)!=ZARC_CONFIG_OK||
    zarc_update_recover_boot(&recovered,&candidate,true,false)!=ZARC_UPDATE_OK||
    !zarc_runtime_init(&runtime,&config,2,0)||
    !zarc_runtime_step(&runtime,0,true,1,0,ZARC_OFF)||
    !runtime.healthy||zarc_update_prepare_confirmation(&recovered,true,true,true)!=ZARC_UPDATE_OK||
    zarc_update_journal_stage(&store,4,&recovered,&slot)!=ZARC_CONFIG_OK)return 1;
 /* Interrupted journal write: do not infer completion from staged bytes. */
 if(zarc_update_journal_load(&store,&policy,&update,&revision)!=ZARC_CONFIG_OK||
    revision!=3||update.phase!=ZARC_UPDATE_TRIAL_REQUESTED||
    zarc_update_journal_commit(&store,slot,4)!=ZARC_CONFIG_OK||
    zarc_update_journal_load(&store,&policy,&recovered,&revision)!=ZARC_CONFIG_OK||
    revision!=4||recovered.phase!=ZARC_UPDATE_CONFIRMING||
    zarc_update_recover_boot(&recovered,&candidate,true,true)!=ZARC_UPDATE_OK||
    !persist_update(&store,&recovered,5))return 1;
 if(zarc_update_journal_load(&store,&policy,&recovered,&revision)!=ZARC_CONFIG_OK||
    revision!=5||recovered.active.image_id!=candidate.image_id||
    !zarc_runtime_publish_update(&runtime,&recovered,revision,0,true)||
    !zarc_runtime_read_update(&runtime,0,&update,&revision,&tick)||
    update.phase!=ZARC_UPDATE_ACTIVE||update.active.image_id!=candidate.image_id||
    zarc_runtime_read_update(&runtime,20,&update,&revision,&tick)||
    !zarc_runtime_stop(&runtime,1,9))return 1;
 puts("ZARC virtual deployment reconciliation: synthetic trial, rollback, journal interruption and expiry verified by scenario");
 return fflush(stdout)==0?0:1;
}
int main(int argc,char **argv){
 if(argc!=2)return 2;
 if(strcmp(argv[1],"--virtual-replay")==0)return virtual_replay();
 if(strcmp(argv[1],"--virtual-deployment")==0)return virtual_deployment();
 char *end;unsigned long long boot=strtoull(argv[1],&end,10);
 if(!boot||*end)return 2;
 if(!zarc_net_init())return 1;
 uint16_t port=0;zarc_socket server=zarc_net_listen(&port);
 if(server==ZARC_BAD_SOCKET){zarc_net_cleanup();return 1;}
 uint64_t start=zarc_net_milliseconds();
 zarc_runtime r={0};
 const zarc_runtime_config config={.endpoint={1,10000},.period=50,.deadline=50,
  .health_limit=2000,.max_validity=5000,.remote_enabled=true};
 virtual_device device={.sequence=1,.observed=ZARC_OFF};
 if(!zarc_runtime_init(&r,&config,(uint64_t)boot,0)||
    !zarc_runtime_step(&r,0,true,device.sequence,0,device.observed)){
  zarc_net_close(server);zarc_net_cleanup();return 1;
 }
 printf("%u\n",(unsigned)port);fflush(stdout);
 zarc_socket peer=ZARC_BAD_SOCKET;zarc_stream stream={0};
 for(;;){
  uint64_t now=zarc_net_milliseconds()-start;
  if(device.pending&&now>=device.due){
   if(now<device.effect.deadline)device.observed=device.effect.desired;
   if(!zarc_runtime_release(&r,&device.effect,now))break;
   device.pending=false;
  }
  if(device.sequence==UINT64_MAX||!zarc_runtime_step(&r,now,true,++device.sequence,now,device.observed))break;
  int ready=zarc_net_readable(peer==ZARC_BAD_SOCKET?server:peer,10);
  if(ready<0)break;
  if(!ready)continue;
  if(peer==ZARC_BAD_SOCKET){peer=zarc_net_accept(server);stream=(zarc_stream){0};continue;}
  uint8_t bytes[512];int n=zarc_net_read(peer,bytes,sizeof bytes);bool ok=n>0;
  size_t pos=0;
  while(ok&&pos<(size_t)n){
   zarc_frame q;size_t used;
   zarc_stream_status s=zarc_stream_feed(&stream,bytes+pos,(size_t)n-pos,&used,&q);pos+=used;
   if(s==ZARC_STREAM_INVALID)ok=false;
   else if(s==ZARC_STREAM_FRAME)ok=reply(&r,&device,peer,&q,now);
   else if(!used)ok=false;
  }
  if(!ok){zarc_net_close(peer);peer=ZARC_BAD_SOCKET;zarc_runtime_disconnect(&r);}
 }
 zarc_net_close(peer);zarc_net_close(server);zarc_net_cleanup();return 1;
}
