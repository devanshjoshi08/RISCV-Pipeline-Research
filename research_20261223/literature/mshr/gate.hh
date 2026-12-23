#pragma once
#include "trace26.hh"
#include <zlib.h>
// The older records carry addresses and registers, no lengths or values.
// Treat accesses as touching one byte at the recorded starting address. This
// suppresses cross-line splits and omits partial store overlaps.
int extra_reads=0;
template<typename F> void from64(const char* file,int limit,F emit) {
    std::vector<Inst> ins;
    if(std::string(file).ends_with("gzprefix")){
        gzFile f=gzopen(file,"rb");assert(f);ins.resize(limit);
        int got=gzread(f,ins.data(),int(limit*sizeof(Inst)));
        assert(got==limit*sizeof(Inst));gzclose(f);
    }else ins=read_records(file,limit);
    for(int i=0;i<limit;i++){
        V2 v{};v.r=ins[i];assert(v.r.ip&&v.r.br<=1&&v.r.tk<=1);
        v.kind=v.r.brtype()==1?2:7;
        if(v.r.rd[1])extra_reads++;
        for(int j=1;j<4;j++)v.r.rd[j]=0;
        v.rs[0]=v.ws[0]=v.ws[1]=1;
        emit(v,i);
    }
}
#define iterate26 from64

// Exact pending statuses. A small tag array indexes a mask with one bit per
// line. Responses and coherence remain at ordinary line granularity. No
// gathering window. The payload pool is a separate optimistic upper bound.
struct Gate {
    int shift=0,ntags=16,nbanks=1;
    std::unordered_map<U,U> pending;
    int rows[8]={};
    long long active=0,tags=0,over16=0,reuse=0,alloc=0,busy=0,loss=0;
    int peak=0;
    int bank(U tag)const {return (tag^(tag>>4))&(nbanks-1);}
    bool room(U first,U last,auto more)const{
        int added[8]={};U prev=~U(0);
        for(U line=first;line<=last;line++){
            if(!more(line))continue;
            U tag=line>>shift;
            if(tag==prev||pending.contains(tag))continue;
            prev=tag;
            int b=bank(tag);
            if(rows[b]+(++added[b])>ntags/nbanks)return false;
        }
        return true;
    }
    U bit(U line)const{return 1ULL<<(line&((1ULL<<shift)-1));}
    void start(U line,bool roi){
        U tag=line>>shift;
        auto& m=pending[tag];
        if(roi){reuse+=!!m;++alloc;}
        if(!m){int b=bank(tag);rows[b]++;assert(rows[b]<=ntags/nbanks);}
        assert(!(m&bit(line)));m|=bit(line);
    }
    void finish(U line){
        U tag=line>>shift;
        auto &m=pending.at(tag);assert(m&bit(line));m^=bit(line);
        if(!m){pending.erase(tag);--rows[bank(tag)];}
    }
    void sample(int n){
        active+=n;tags+=pending.size();over16+=n>16;peak=std::max(n,peak);
        busy+=pending.size()==ntags;assert(pending.size()<=n);
    }
};
