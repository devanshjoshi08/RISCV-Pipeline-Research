// Produce a frozen address-ready order for probing queue representations.
// Only an ordering screen. No replay, wrong path, MSHRs, translation, coherence.
#pragma once
#include "v2reader.h"
#include <array>
#include <memory>
#include <iostream>
using namespace std;
struct Op {
    int n=0,addr=0,retire=0,data=0,width=0;bool write=false;
    u64 ea=0,pc=0;
};
struct AccessCache {
    struct Line{u64 tag=~0ULL;int last=-1;};
    vector<Line> lines;
    int sets,ways;
    AccessCache(int kb,int ways):lines(kb*1024/64),sets(int(lines.size())/ways),ways(ways){}
    bool hit(u64 block,int n) {
        int start=(block%sets)*ways,v=start;
        for(int j=start;j<start+ways;j++){
            if(lines[j].tag==block) {lines[j].last=n;return true;}
            if(lines[j].last<lines[v].last)v=j;
        }
        lines[v]={block,n};return false;
    }
};
struct QSample {
    static constexpr int W=512,SQ=114,LQ=192,C=8,F=6;
    int regs[256]{},commit[W]{},dispatch[F]{},lq[LQ]{},sn=0,ln=0,last_ret=0,last_dec=0,front=0;
    Op sq[SQ]{};
    int config=0;
    AccessCache l1{48,12},l2{1024,8};
    u64 gh=0;
    unsigned char gshare[1<<16]{};
    vector<Op> ops,misses;
    struct Ports {
       int last[8192]{},used[8192]{};
       int reserve(int t,int cap){
          while(true){
             int x=t%8192;
             require(last[x]<=t,"port alias");
             if(last[x]!=t){last[x]=t;used[x]=0;}
             if(used[x]<cap){used[x]++;return t;}
             t++;
          }
       }
    } lports,sports;
    int latency(u64 ea,int n) {
       bool hot=l1.hit(ea>>6,n);
       if(!(config&1))return hot?4:12;
       bool warm=l2.hit(ea>>6,n);
       return hot?4:warm?14:160;
    }
    QSample(int cfg):config(cfg) {ops.reserve(1<<20);}
    void step(int n,u64 pc,u64 ea,int lw,u64 sea,int sw,int ni,const u8* src,int no,const u8* dst,
              int addr_inputs,int update,bool cond,bool taken,bool arm,bool slow,bool load,bool store) {
        int dec=max({last_dec,dispatch[n%F]+1,commit[n%W]+1,front});
        if(load)dec=max(dec,lq[ln%LQ]+1);
        if(store)dec=max(dec,sq[sn%SQ].retire+1);
        last_dec=dispatch[n%F]=dec;
        int issue=dec+2,store_data=dec+1;
        for(int j=0;j<ni;j++){
            int r=src[j];
            if(!arm && (!r||r==26||(r==6 && (load||store))))continue;
            if(!store || j<addr_inputs)issue=max(issue,regs[r]);
            if(store && (j>=addr_inputs||!arm))store_data=max(store_data,regs[r]);
        }
        int done=issue+(slow?3:1),probe=issue+1;
        int store_addr=issue+1;
        if(store && (config&8))store_addr=sports.reserve(store_addr,2);
        if(load) {
            int addr=0,value=0;
            u64 need=lw==64?~0ULL:((1ULL<<lw)-1);
            for(int j=1;j<=min(sn,SQ);j++){
                auto& s=sq[(sn-j)%SQ];
                if(s.retire<dec||!need)break;
                if(s.ea>=ea+lw||ea>=s.ea+s.width)continue;
                int lo=int(max(ea,s.ea)-ea),hi=int(min(ea+lw,s.ea+s.width)-ea);
                u64 cover=~0ULL<<lo;
                if(hi<64)cover&=(1ULL<<hi)-1;
                if(!(cover&need))continue;
                need&=~cover;addr=max(addr,s.addr);value=max(value,s.data);
            }
            if(!(config&4))probe=max(probe,addr);
            if(config&8)probe=lports.reserve(probe,3);
            int hit=latency(ea,n);
            done=max(max(probe,addr)+(need?hit-1:3),value+2);
        }
        if(store){
            if(!load) {latency(sea,n);done=max(store_addr,store_data);}
            else {store_data=max(store_data,done+1);done=max(store_data,store_addr);}
        }
        if(cond && !(config&2)){
            auto& c=gshare[((pc>>1)^gh)&65535];bool miss=(c>=2)!=taken;
            c=taken?min(c+1,3):max(c-1,0);gh=gh*2+taken;
            if(miss){front=max(front,done+10);misses.push_back({n,done,done,done,0,false,0,pc});}
        }
        int retire=max({last_ret,done+1,commit[(n+W-C)%W]+1});
        commit[n%W]=last_ret=retire;
        if(load){
            ops.push_back({n,probe,retire,done,lw,false,ea,pc});
            lq[ln++%LQ]=retire;
        }
        if(store){
            Op s{n,store_addr,retire,store_data,sw,true,sea,pc};
            ops.push_back(s);sq[sn++%SQ]=s;
        }
        for(int j=0;j<no;j++){
            int r=dst[j];if(arm?r==65:(!r||r==26))continue;
            regs[r]=r==update?max(dec+2,regs[r])+1:done;
        }
    }
    void ingest(const string& f,int end) {
        if(f.ends_with(".gz")){
           Reader reader(f);Inst a;
           for(int n=1;n<=end;n++){
              require(reader.next(a)&&a.size<=64,"CBP unsupported");
              step(n,a.pc,a.ea,a.size,a.ea,a.size,a.nin,a.src,a.nout,a.dst,a.addr_inputs(),a.upd?a.base:-1,a.type==3,a.taken,true,a.type==6||a.type==7,a.load(),a.store());
           }
        }else{
           V2Reader reader(f);int got=reader.scan(end,[&](int n,const V2&a){
              require(!a.ld[1] && !a.sto[1] && a.features==3 && a.lsize[0]<=64 && a.ssize[0]<=64,"unsupported v2");
              step(n,a.pc,a.ld[0],a.lsize[0],a.sto[0],a.ssize[0],4,a.src,2,a.dst,4,-1,a.br&&a.branch_type==2,a.taken,false,a.type!=0,a.ld[0],a.sto[0]);
           });
           require(got==end,"short v2");
        }
        sort(ops.begin(),ops.end(),[](const Op& a,const Op& b){
           if(a.addr!=b.addr)return a.addr<b.addr;
           if(a.write!=b.write)return a.write>b.write;
           return a.n<b.n;
        });
    }
};
