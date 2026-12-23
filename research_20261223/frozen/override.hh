#pragma once
#include <vector>
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <cstdlib>
namespace control {
struct Event {
    uint64_t pc;
    uint32_t id,fetch,done,trained;
    uint8_t actual,pred,forced,bank,warm,issued,lookup,alt;
};
static_assert(sizeof(Event)==32);
struct Freeze {
    unsigned n=0,corrections=0,damage=0,changed=0,late=0;
    int mode=-1;
    std::vector<Event> a,b;
    Freeze(){
        mode=std::atoi(std::getenv("MODE"));
        assert(mode>=0&&mode<=4);
        auto read=[](auto&v,const char*key){
            FILE*f=std::fopen(std::getenv(key),"rb");assert(f);
            Event x;
            while(std::fread(&x,sizeof(x),1,f))v.push_back(x);
            assert(std::feof(f)&&std::fclose(f)==0&&!v.empty());
        };
        read(a,"BASE");read(b,"CHALLENGE");
    }
    bool next(unsigned id,uint64_t pc,bool y,bool forced,bool fallback){
        unsigned k=n++;
        auto at=[&](const auto&v)->bool{
            if(k>=v.size()){assert(id>=1500000);late++;return fallback;}
            const auto&x=v[k];
            assert(x.id==id&&x.pc==pc&&x.actual==y&&forced==x.forced&&(x.pred||forced)==x.issued);
            return x.issued;
        };
        if(mode==4)return at(b);
        auto p=at(a);
        if(id<505000||id>=1500000)return p;
        auto q=at(b);
        if(p==q)return p;
        if(q==y)corrections++;else damage++;
        bool override=(mode==3)||(mode==1&&q==y)||(mode==2&&q!=y);
        changed+=override;
        return override?q:p;
    }
    ~Freeze(){
        FILE*f=std::fopen(std::getenv("FROZEN"),"w");assert(f);
        std::fprintf(f,"%u,%u,%u,%u,%u\n",n,corrections,damage,changed,late);
        assert(std::fclose(f)==0);
    }
};
inline Freeze&instance(){static Freeze d;return d;}
}
