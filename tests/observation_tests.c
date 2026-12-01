#include "zarc/observations.h"
#include <stdio.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);return 1;}}while(0)
static int atomic_reconciliation(void){
 zarc_controller c;zarc_endpoint_config p[]={{1,4},{2,4}};
 zarc_observation_stream s;zarc_observation o;uint64_t cursor;zarc_observation_event event;
 CHECK(zarc_controller_init(&c,p,2,7,20,0)&&zarc_observation_stream_init(&s,&c));
 CHECK(zarc_controller_ready(&c,1,true)&&zarc_controller_ready(&c,2,true));
 s.sequence=UINT64_MAX-1;
 CHECK(!zarc_observation_stream_sync(&s,&c)&&!s.valid);
 CHECK(s.sequence==UINT64_MAX-1&&s.retained==0&&s.head==0);
 CHECK(!s.current[0].ready&&!s.current[1].ready);
 CHECK(!zarc_observation_barrier(&s,1,&o,&cursor));
 CHECK(zarc_observation_next(&s,7,0,&event)==ZARC_EVENT_INVALID);
 CHECK(zarc_observation_stream_init(&s,&c)&&s.sequence==0&&s.retained==0);
 CHECK(zarc_controller_ready(&c,1,false));
 s.current[1].id=99; /* a later endpoint cannot be observed */
 CHECK(!zarc_observation_stream_sync(&s,&c)&&!s.valid);
 CHECK(s.sequence==0&&s.retained==0&&s.current[0].ready);
 CHECK(zarc_observation_stream_init(&s,&c));
 s.count=ZARC_CONTROLLER_DOMAINS+1u;
 CHECK(!zarc_observation_barrier(&s,1,&o,&cursor));
 CHECK(zarc_observation_next(&s,7,0,&event)==ZARC_EVENT_INVALID);
 CHECK(zarc_observation_stream_init(&s,&c));
 s.retained=1;
 CHECK(!zarc_observation_stream_sync(&s,&c));
 CHECK(zarc_observation_next(&s,7,0,&event)==ZARC_EVENT_INVALID);
 CHECK(zarc_observation_stream_init(&s,&c));
 s.head=ZARC_EVENT_LIMIT;
 CHECK(!zarc_observation_stream_sync(&s,&c));
 CHECK(!zarc_observation_barrier(&s,1,&o,&cursor));
 return 0;
}
int main(void){
 CHECK(atomic_reconciliation()==0);
 zarc_controller c;zarc_endpoint_config p[]={{1,4},{2,4}};
 CHECK(zarc_controller_init(&c,p,2,7,20,0));
 zarc_observation_stream s;zarc_observation o;uint64_t cursor;zarc_observation_event event;
 CHECK(zarc_observation_stream_init(&s,&c));
 CHECK(zarc_observation_barrier(&s,1,&o,&cursor)&&cursor==0&&o.quality==ZARC_QUALITY_UNKNOWN);
 CHECK(zarc_controller_ready(&c,1,true));
 CHECK(zarc_controller_feedback(&c,1,7,1,1,1,ZARC_OFF));
 CHECK(zarc_observation_stream_sync(&s,&c));
 CHECK(zarc_observation_next(&s,7,cursor,&event)==ZARC_EVENT_AVAILABLE&&event.sequence==1&&event.observation.value==ZARC_OFF);
 cursor=event.sequence;
 CHECK(zarc_controller_feedback(&c,2,7,1,2,2,ZARC_ON));
 CHECK(zarc_observation_stream_sync(&s,&c));
 CHECK(zarc_observation_next(&s,7,cursor,&event)==ZARC_EVENT_AVAILABLE&&event.observation.id==2);
 CHECK(zarc_controller_tick(&c,6)&&zarc_observation_stream_sync(&s,&c));
 CHECK(zarc_observation_barrier(&s,1,&o,&cursor)&&o.quality==ZARC_QUALITY_STALE);
 CHECK(zarc_observation_next(&s,7,cursor,&event)==ZARC_EVENT_EMPTY);
 uint64_t old=cursor;CHECK(s.sequence==(uint64_t)s.retained);
 for(uint64_t i=2;i<12;++i){
  CHECK(zarc_controller_feedback(&c,1,7,i,i+6,i+6,i%2?ZARC_ON:ZARC_OFF));
  CHECK(zarc_observation_stream_sync(&s,&c));
 }
 CHECK(s.retained==ZARC_EVENT_LIMIT&&s.sequence==old+10u);
 CHECK(s.sequence-(uint64_t)s.retained==old+10u-ZARC_EVENT_LIMIT);
 CHECK(zarc_observation_next(&s,7,old,&event)==ZARC_EVENT_GAP);
 CHECK(zarc_observation_next(&s,7,s.sequence-(uint64_t)s.retained,&event)==ZARC_EVENT_AVAILABLE);
 CHECK(event.sequence==s.sequence-(uint64_t)s.retained+1u);
 CHECK(zarc_observation_barrier(&s,1,&o,&cursor));
 CHECK(zarc_observation_next(&s,8,cursor,&event)==ZARC_EVENT_GAP);
 CHECK(zarc_observation_next(&s,7,cursor,&event)==ZARC_EVENT_EMPTY);
 puts("Observation barrier and gap contracts passed");return 0;
}
