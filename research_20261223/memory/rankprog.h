#pragma once
// True address-event simulation of a compressed age summary. In-order release.
// Every accepted answer cross-checked against the exhaustive older-store scan.
// No feedback of port contention into the trace. Tail numbers are stress metrics.
#include "qsample.h"
#include "rank.h"
#include <deque>
struct QueueCost {
    long long slow=0,service=0,waiting=0,wait8=0,wait32=0,over4=0,maximum=0;
    int free=0;
    deque<int> outstanding;
    void probe(int t,int cycles) {
       while(!outstanding.empty()&&outstanding.front()<=t)outstanding.pop_front();
       int stall=max(0,free-t);
       free=t+stall+cycles;
       slow++;service+=cycles;waiting+=stall;wait8+=stall>=8;wait32+=stall>=32;
       over4+=outstanding.size()>=4;
       maximum=max(maximum,(long long)stall);
       outstanding.push_back(free);
    }
};
struct Banks {
    int avail[8]{};
    long long ops=0,conflicts=0,wait=0,maxwait=0;
    void add(unsigned k,int t){
       auto& end=avail[k%8];
       int delay=max(0,end-t);
       ops++;wait+=delay;conflicts+=delay>0;maxwait=max(maxwait,(long long)delay);
       end=t+delay+1;
    }
};
struct ByStore {
    vector<const Op*> stores;
    vector<u32> ord;
    vector<Op> miss;
    ByStore(QSample& schedule,int end):ord(end+2,0),miss(schedule.misses){
        for(auto& o:schedule.ops)if(o.write)ord[o.n]=1;
        int id=1;
        for(auto& n:ord){int old=n;n=id;id+=old;}
        stores.resize(id);
        for(auto& o:schedule.ops)if(o.write)stores[ord[o.n]]=&o;
        sort(miss.begin(),miss.end(),[](auto& a,auto& b){return a.addr<b.addr;});
    }
};
