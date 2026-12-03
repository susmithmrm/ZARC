// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <chrono>
#include <array>
#include <cstdint>
#include <future>
#include <iostream>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include "silkit/SilKit.hpp"
#include "silkit/services/all.hpp"
#include "zarc/control.h"
#include "seeded_scenario.h"

using namespace std::chrono_literals;
using SilKit::Services::Orchestration::OperationMode;
using SilKit::Services::PubSub::PubSubSpec;
using Bytes=std::vector<uint8_t>;

int main(int argc,char** argv) {
    try {
        if(argc!=3&&argc!=4)throw std::runtime_error("role scenario and optional fixed seed required");
        const bool seeded=argc==4;
        uint32_t rng=0;
        if(seeded){
            const std::string seed=argv[3];
            if(seed=="0")rng=0;
            else if(seed=="1")rng=1;
            else if(seed=="4294967295")rng=UINT32_MAX;
            else throw std::runtime_error("unsupported fixed seed");
        }
        std::string role=argv[1],name=argv[2];
        if(role!="sensor"&&role!="ecu")throw std::runtime_error("invalid role");
        unsigned s=0;
        for(;s<ZARC_REFERENCE_SCENARIOS;++s)if(name==zarc_reference_name(static_cast<zarc_reference_scenario>(s)))break;
        if(s==ZARC_REFERENCE_SCENARIOS)throw std::runtime_error("unknown scenario");
        const auto scenario=static_cast<zarc_reference_scenario>(s);
        zarc_thermal state{};
        if(!zarc_thermal_init(&state,{25000,40000,20}))throw std::runtime_error("init failed");
        std::array<std::optional<zarc_temperature>,ZARC_REFERENCE_STEPS> inbox{};
        unsigned sent=0,consumed=0;
        bool failed=false;
        auto config=SilKit::Config::ParticipantConfigurationFromString("Middleware:\n  AcceptorUris: [tcp://127.0.0.1:0]\n");
        auto participant=SilKit::CreateParticipant(config,"ZARC-"+role,"silkit://127.0.0.1:8500");
        auto* life=participant->CreateLifecycleService({OperationMode::Coordinated});
        auto* time=life->CreateTimeSyncService();
        PubSubSpec topic{"ZARC.TemperatureFixture.v1","text/plain"};
        auto fail=[&](const std::string& reason){
            failed=true;
            life->ReportError(reason);
        };
        auto* publisher=role=="sensor"?participant->CreateDataPublisher("Sensor",topic):nullptr;
        if(role=="ecu"){
            participant->CreateDataSubscriber("TemperatureInput",topic,[&](auto*,const auto& event){
                if(failed)return;
                if(event.data.size()==0||event.data.size()>96){fail("invalid sample length");return;}
                std::string raw(event.data.begin(),event.data.end());
                std::istringstream input(raw);
                unsigned generation=0,quality=0;
                uint64_t seq=0,measured=0;
                int64_t temp=0;
                char extra=0;
                if(!(input>>generation>>seq>>measured>>temp>>quality)||(input>>extra)||
                   generation>=ZARC_REFERENCE_STEPS||seq>4||measured>40||
                   temp<INT32_MIN||temp>INT32_MAX||quality>1||inbox[generation].has_value()||
                   event.timestamp!=std::chrono::milliseconds(generation*10)){
                    fail("sample identity, timestamp, or bounds mismatch");return;
                }
                inbox[generation]=zarc_temperature{seq,measured,static_cast<int32_t>(temp),static_cast<zarc_quality>(quality)};
            });
        }
        time->SetSimulationStepHandler([&](std::chrono::nanoseconds now,std::chrono::nanoseconds step){
            if(failed)return;
            if(step!=10ms||now.count()<0||now%10ms!=0ns){fail("unexpected virtual time");return;}
            const auto tick=now/10ms;
            if(tick>6){fail("unexpected step beyond fixture");return;}
            if(publisher){
                if(tick<ZARC_REFERENCE_STEPS){
                    if(static_cast<unsigned>(tick)!=sent){fail("sensor step skipped");return;}
                    auto sample=seeded?zarc_seeded_input(scenario,static_cast<size_t>(tick),&rng):
                        zarc_reference_input(scenario,static_cast<size_t>(tick));
                    std::ostringstream wire;
                    wire<<tick<<" "<<sample.sequence<<" "<<sample.measured_ms<<" "<<sample.temperature_mc<<" "<<static_cast<int>(sample.quality);
                    const std::string raw=wire.str();
                    publisher->Publish(Bytes(raw.begin(),raw.end()));
                    ++sent;
                }
                return;
            }
            if(tick==0)return;
            if(tick<=ZARC_REFERENCE_STEPS){
                const auto i=static_cast<size_t>(tick-1);
                // Only prior-step messages are guaranteed by upstream time synchronization.
                if(i!=consumed||!inbox[i]){fail("missing prior-step input");return;}
                const auto sample=*inbox[i];
                const uint64_t logical=static_cast<uint64_t>(i)*10;
                const auto result=zarc_thermal_step(&state,&sample,logical);
                std::cout<<"ZARC_SYNC_FRAME {\"generation\":"<<i<<",\"now_ms\":"<<logical
                    <<",\"sequence\":"<<sample.sequence<<",\"measured_ms\":"<<sample.measured_ms
                    <<",\"temperature_mc\":"<<sample.temperature_mc<<",\"input_quality\":"<<static_cast<int>(sample.quality)
                    <<",\"simulated_demand_permille\":"<<result.simulated_demand_permille<<",\"fault\":"<<static_cast<int>(result.fault)
                    <<",\"silkit_virtual_ms\":"<<tick*10<<"}"<<std::endl;
                ++consumed;
                return;
            }
            life->Stop("bounded coordinated fixture ended");
        },10ms);
        auto completion=life->StartLifecycle();
        if(completion.wait_for(45s)!=std::future_status::ready)throw std::runtime_error("coordinated lifecycle timeout");
        if(completion.get()!=SilKit::Services::Orchestration::ParticipantState::Shutdown||failed||
           (publisher?sent:consumed)!=ZARC_REFERENCE_STEPS)throw std::runtime_error("incomplete coordinated fixture");
        std::cout<<"ZARC_SYNC_COMPLETE "<<role<<std::endl;
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}
}
