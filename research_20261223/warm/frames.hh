// Snapshot fresh physical-page assignments for one core. Live first-touch
// penalties, page walks and page requests are retained even on replay.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <map>
#include <set>
#include <utility>
namespace frames {
using U=uint64_t;
using Key=std::pair<unsigned,U>;
inline bool fast=true;
inline U cycle=0;
struct Ledger{
    std::map<Key,U> assigned;
    std::set<U> used;
    std::set<Key> touched;
    FILE*log=nullptr;
    bool replay=false;
    U reserve=32768;
    Ledger(){
        if(auto s=std::getenv("REMAP")){
            FILE*in=std::fopen(s,"r");assert(in);replay=true;
            unsigned level;unsigned long long page,pfn;
            while(std::fscanf(in,"%u %llu %llu",&level,&page,&pfn)==3){
                assert(assigned.emplace(Key{level,page},pfn).second);
                assert(used.insert(pfn).second);
            }
            assert(std::feof(in)&&std::fclose(in)==0&&!assigned.empty());
        }
        log=std::fopen(std::getenv("MAPLOG"),"w");assert(log);
    }
    U choose(unsigned level,U page,U generated){
        Key k{level,page};
        assert(touched.insert(k).second);
        U pfn=generated;
        bool extra=false;
        if(replay){
            auto p=assigned.find(k);
            if(p==assigned.end()){
                extra=true;
                while(used.count(reserve))reserve++;
                pfn=reserve++;
                assert(pfn<65536);assert(used.insert(pfn).second);
            }else pfn=p->second;
        }else assert(used.insert(pfn).second);
        std::fprintf(log,"%u,%llu,%llu,%llu,%d,%llu,%d\n",level,(unsigned long long)page,(unsigned long long)pfn,(unsigned long long)generated,
            int(fast),(unsigned long long)cycle,int(extra));
        return pfn;
    }
    ~Ledger(){assert(std::fclose(log)==0);}
};
inline Ledger&log(){static Ledger l;return l;}
}
