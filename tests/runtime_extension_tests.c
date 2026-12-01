#include "zarc/runtime.h"
#include <stdio.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);return 1;}}while(0)
typedef struct {bool fail,fail_start,fail_quiesce;unsigned started,suspended,resumed,released,quiesced;} fixture;
static bool init(void *p){return !((fixture *)p)->fail;}
static bool start(void *p){fixture *f=p;++f->started;return !f->fail_start;}
static bool quiesce(void *p,uint64_t deadline){fixture *f=p;++f->quiesced;return deadline!=0&&!f->fail_quiesce;}
static bool suspend_service(void *p){++((fixture *)p)->suspended;return true;}
static bool resume_service(void *p){++((fixture *)p)->resumed;return true;}
static void release(void *p){++((fixture *)p)->released;}
static int required_startup_failure(void){
 fixture required={.fail=true},independent={0};zarc_runtime r={0};
 zarc_service_descriptor extensions[]={
  {.id=3,.required=true,.dependency_count=2,.dependencies={1,2},
   .context=&required,.init=init,.start=start,.quiesce=quiesce,.suspend=suspend_service,.resume=resume_service,.release=release},
  {.id=4,.required=false,.dependency_count=1,.dependencies={1},
   .context=&independent,.init=init,.start=start,.quiesce=quiesce,.suspend=suspend_service,.resume=resume_service,.release=release}
 };
 zarc_runtime_config cfg={.endpoint={1,30},.period=10,.deadline=8,.health_limit=25,.max_validity=50,
  .remote_enabled=true,.remote_service=3,.extensions=extensions,.extension_count=2};
 CHECK(!zarc_runtime_init(&r,&cfg,11,0));
 CHECK(!r.running&&!r.healthy&&!r.composition.active&&!zarc_runtime_remote_ready(&r));
 CHECK(required.started==0&&required.released==0);
 CHECK(independent.started==1&&independent.quiesced==1&&independent.released==1);
 for(size_t i=0;i<r.composition.count;++i)CHECK(!r.composition.acquired[i]&&r.composition.states[i]==ZARC_SERVICE_STOPPED);
 CHECK(!zarc_runtime_step(&r,0,true,1,0,ZARC_OFF));
 CHECK(zarc_runtime_open(&r,1,7,1,0,0)==ZARC_CONN_UNAVAILABLE);
 required.fail=false;required.fail_start=true;independent.fail_quiesce=true;
 CHECK(!zarc_runtime_init(&r,&cfg,12,10));
 CHECK(required.started==1&&required.released==1);
 CHECK(independent.started==2&&independent.quiesced==2&&independent.released==2);
 CHECK(!r.running&&!r.composition.active);
 for(size_t i=0;i<r.composition.count;++i)CHECK(!r.composition.acquired[i]);
 required.fail_start=false;independent.fail_quiesce=false;
 CHECK(zarc_runtime_init(&r,&cfg,13,20)&&zarc_composition_required_ready(&r.composition));
 CHECK(zarc_runtime_step(&r,20,true,1,20,ZARC_OFF)&&r.healthy);
 CHECK(zarc_runtime_stop(&r,21,30)&&required.released==2&&independent.released==3);
 return 0;
}
int main(void){
 CHECK(required_startup_failure()==0);
 fixture f={.fail=true};zarc_runtime r={0};
 zarc_service_descriptor s={.id=3,.required=false,.dependency_count=2,.dependencies={1,2},
  .context=&f,.init=init,.start=start,.quiesce=quiesce,.suspend=suspend_service,.resume=resume_service,.release=release};
 zarc_runtime_config cfg={.endpoint={1,30},.period=10,.deadline=8,.health_limit=25,.max_validity=50,
 .remote_enabled=true,.remote_service=3,.extensions=&s,.extension_count=1};
 CHECK(zarc_runtime_init(&r,&cfg,11,0));
 CHECK(zarc_runtime_step(&r,0,true,1,0,ZARC_OFF)&&r.healthy&&r.endpoint_healthy[0]);
 CHECK(!zarc_runtime_remote_ready(&r));
 CHECK(zarc_runtime_open(&r,1,7,1,0,0)==ZARC_CONN_UNAVAILABLE);
 zarc_controller_effect e;
 CHECK(zarc_runtime_local(&r,ZARC_ON,true,0,20,true,&e)==ZARC_CONN_ACCEPTED);
 CHECK(zarc_runtime_release(&r,&e,1));
 CHECK(zarc_runtime_step(&r,10,true,2,10,ZARC_ON));
 CHECK(zarc_runtime_stop(&r,11,20));
 f.fail=false;
 CHECK(zarc_runtime_init(&r,&cfg,12,20)&&f.started==1);
 CHECK(zarc_runtime_step(&r,20,true,1,20,ZARC_OFF)&&r.healthy&&zarc_runtime_remote_ready(&r));
 CHECK(zarc_runtime_suspend(&r,21,30)&&f.suspended==1&&!zarc_runtime_remote_ready(&r));
 CHECK(zarc_runtime_resume(&r,30)&&f.resumed==1);
 CHECK(!r.healthy&&zarc_runtime_step(&r,30,true,2,30,ZARC_OFF)&&r.healthy);
 CHECK(zarc_runtime_stop(&r,31,40)&&f.released==1);
 puts("Profile service lifecycle and independent local admission passed");return 0;
}
