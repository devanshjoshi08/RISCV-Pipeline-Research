#pragma once
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include "tage.hpp"
#include "phase.hpp"

// Pinned CBP assigns a unique, increasing seq_no to each uop. The other
// identity fields and predicted/resolved bits are retained for checks only.
struct Clocked {
    using U = uint32_t;
    using L = uint64_t;
    struct Ticket {
        L pc,cycle;
        U h;
        uint8_t piece;
        bool prediction;
        int outcome;
    };
    CompactTage table;
    std::unordered_map<L,Ticket> requests;
    U mode=0,h=0;
    Phase rule{30,22,2,0};

    // Diagnostics do not participate in direction, history or training.
    std::ofstream records;
    U raw=0;
    L predictions=0,specs=0,errors=0,updates=0,reversals=0,peak=0;
    L minDelay=UINT64_MAX,maxDelay=0,totalDelay=0,lastUpdated=0,lastSeq=0;
    L sameCycle=0,lastCycle=UINT64_MAX,latestWrite=UINT64_MAX,visibleNow=0;

    void setup() {
        const char *arg=std::getenv("E23_POLICY");
        assert(arg);
        mode=std::stoul(arg);
        assert(mode==0 || mode==1 || mode==3);
        rule=Phase(30,22,2,mode);
        records.open("predictions.bin",std::ios::binary);
        assert(records);
    }

    bool predict(L seq,uint8_t piece,L pc,L cycle) {
        assert(!(pc & 3) && (!predictions || seq>lastSeq));
        assert((mode==0 ? h==raw : rule.decode(h)==(raw & rule.low)));
        const bool answer=table.predict(U(pc),h);
        const auto inserted=requests.emplace(seq,Ticket{pc,cycle,h,piece,answer,-1});
        assert(inserted.second);
        ++predictions;
        lastSeq=seq;
        peak=std::max(peak,L(requests.size()));
        sameCycle+=lastCycle==cycle;
        visibleNow+=latestWrite==cycle;
        lastCycle=cycle;
        return answer;
    }

    void speculative(L seq,uint8_t piece,L pc,bool y,bool guess) {
        auto &q=requests.at(seq);
        assert(q.outcome==-1 && q.pc==pc && q.piece==piece && q.prediction==guess && q.h==h);
        q.outcome=int(y);
        ++specs;
        errors+=y!=guess;
        const U address=U(pc);
        records.write(reinterpret_cast<const char*>(&address),sizeof(address));
        records.write(reinterpret_cast<const char*>(&h),sizeof(h));
        records.put(char(unsigned(y) | (unsigned(guess)<<1)));
        // Correct-path trace. CBP stalls fetch on a wrong guess and supplies
        // resolve_dir in spec_update, just as in the reference interface.
        h=rule.next(h,y);
        raw=((raw<<1)|U(y)) & rule.mask;
    }

    void execute(L seq,uint8_t piece,L pc,bool y,bool guess,L cycle) {
        const auto &q=requests.at(seq);
        assert(q.pc==pc && q.piece==piece && q.prediction==guess &&
               q.outcome==int(y) && cycle>q.cycle);
        table.train(U(pc),q.h,y);
        const L delay=cycle-q.cycle;
        minDelay=std::min(minDelay,delay);
        maxDelay=std::max(maxDelay,delay);
        totalDelay+=delay;
        ++updates;
        reversals+=seq<lastUpdated;
        lastUpdated=seq;
        assert(latestWrite==UINT64_MAX || cycle>=latestWrite);
        latestWrite=cycle;
        requests.erase(seq);
    }

    void terminate() {
        records.close();
        assert(records && specs==predictions && updates+requests.size()==specs);
        std::cout<<"E23 policy="<<mode<<" predictions="<<predictions<<" errors="<<errors
                 <<" updates="<<updates<<" pending="<<requests.size()<<" peak="<<peak
                 <<" reversals="<<reversals<<" min_delay="<<minDelay<<" max_delay="<<maxDelay
                 <<" delay_sum="<<totalDelay<<" same_cycle="<<sameCycle
                 <<" same_cycle_after_write="<<visibleNow<<'\n';
    }
};
static Clocked model;
