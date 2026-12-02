// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <fstream>
#include <future>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
#include "silkit/SilKit.hpp"
#include "silkit/services/all.hpp"

using namespace std::chrono_literals;
using SilKit::Services::Orchestration::OperationMode;
using SilKit::Services::PubSub::PubSubSpec;
using Bytes=std::vector<uint8_t>;
constexpr std::size_t MaxBytes=65536;

static Bytes read_record(const char* path) {
    std::ifstream input(path,std::ios::binary);
    if (!input) throw std::runtime_error("record open failed");
    Bytes data;
    for (char c;input.get(c);) {
        if (data.size()==MaxBytes) throw std::runtime_error("record size exceeded");
        data.push_back(static_cast<uint8_t>(c));
    }
    if (data.empty() || !input.eof()) throw std::runtime_error("record read failed");
    return data;
}

int main(int argc,char** argv) {
    try {
        if (argc!=4) throw std::runtime_error("role record-path received-path required");
        const std::string role=argv[1];
        if (role!="producer" && role!="observer") throw std::runtime_error("invalid role");
        const auto expected=read_record(argv[2]);
        std::promise<void> started;
        auto ready=started.get_future();
        std::mutex mutex;
        std::condition_variable changed;
        Bytes received;
        bool invalid=false;
        auto config=SilKit::Config::ParticipantConfigurationFromString(
            "Middleware:\n  AcceptorUris: [tcp://127.0.0.1:0]\n");
        auto participant=SilKit::CreateParticipant(config,"ZARC-"+role,"silkit://127.0.0.1:8500");
        auto* lifecycle=participant->CreateLifecycleService({OperationMode::Autonomous});
        lifecycle->SetStartingHandler([&started](){started.set_value();});
        PubSubSpec topic{"ZARC.ReferenceRecording.v1","application/json"};
        if (role=="observer") {
            participant->CreateDataSubscriber("ReferenceObserver",topic,
                [&](auto*,const auto& event) {
                    std::lock_guard<std::mutex> lock(mutex);
                    if (event.data.size()>MaxBytes || event.data.size()!=expected.size()) {
                        invalid=true;
                    } else {
                        Bytes candidate(event.data.begin(),event.data.end());
                        if (candidate!=expected) invalid=true;
                        else if(received.empty()) received=std::move(candidate);
                    }
                    changed.notify_one();
                });
        }
        auto* publisher=role=="producer"?participant->CreateDataPublisher("ReferenceProducer",topic):nullptr;
        auto completion=lifecycle->StartLifecycle();
        if (ready.wait_for(10s)!=std::future_status::ready)
            throw std::runtime_error("lifecycle did not start");
        bool success=true;
        if (publisher) {
            // Fixed repetition permits discovery delay. Immutable observation only;
            // this is not command retry or a synchronized simulation step.
            for (int i=0;i<30;++i) {
                publisher->Publish(expected);
                std::this_thread::sleep_for(100ms);
            }
        } else {
            std::unique_lock<std::mutex> lock(mutex);
            changed.wait_for(lock,10s,[&](){return invalid || !received.empty();});
            success=!invalid && received==expected;
        }
        lifecycle->Stop("bounded recording fixture ended");
        if (completion.wait_for(10s)!=std::future_status::ready)
            throw std::runtime_error("lifecycle did not finish");
        if (completion.get()!=SilKit::Services::Orchestration::ParticipantState::Shutdown)
            throw std::runtime_error("unexpected final lifecycle state");
        if (!publisher) {
            std::lock_guard<std::mutex> lock(mutex);
            if (!success || invalid || received!=expected)
                throw std::runtime_error("observation missing or mismatched");
            std::ofstream output(argv[3],std::ios::binary|std::ios::trunc);
            output.write(reinterpret_cast<const char*>(received.data()),static_cast<std::streamsize>(received.size()));
            if (!output) throw std::runtime_error("received record write failed");
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
