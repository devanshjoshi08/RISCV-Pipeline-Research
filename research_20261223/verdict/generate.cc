#include "../memory/cbp.h"
#include "rows.hh"
#include <cstring>
#include <iostream>
#include <algorithm>
#include <deque>
#include <unordered_map>
#include <array>
#include <vector>
#include <fstream>
using namespace std;
#include "seznec_cbp2025.h"
static CBP2025 pred;
struct Pending{int i;u64 pc,next;bool y,p;};
int main(int argc,char**argv){
    assert(argc==3);
    Reader f(argv[1],160u<<20);ofstream out(argv[2],ios::binary);Inst r;
    constexpr u64 pc=0xfffff0d55efcull,centerPC=pc-0x68;
    deque<Pending> pending;
    array<int,66> reg{};array<u64,66> value{};
    u64 center=0,a0=0,b0=0;
    int n=0,total=0,cases=0,wrong=0,sites=0,partial=0,old=0,data=0,trig=0,step=0;
    unordered_map<u64,int>last;
    Event blank{};out.write((char*)&blank,sizeof(blank));
    auto drain=[&](int when){
        while(!pending.empty()&&pending.front().i+64<=when){
            auto a=pending.front();pending.pop_front();
            pred.update(a.i,0,a.pc,a.y,a.p,a.next);
        }
    };
    while(f.next(r)){
        ++n;Event x{};x.kind=r.type;
        x.latency=(r.type==6||r.type==7)?3:1;
        auto parent=[&](int p){
            if(!p)return;
            assert(p<n&&x.count<10);
            if(find(x.parents,x.parents+x.count,p)==x.parents+x.count)x.parents[x.count++]=p;
        };
        for(int j=0;j<r.nin;j++)if(r.src[j]!=65)parent(reg[r.src[j]]);
        if(r.branch()){
            drain(n);
            if(r.type==3){
                bool p=pred.predict(n,0,r.pc);x.miss=p!=bool(r.taken);
                pred.history_update(n,0,r.pc,1,r.taken,r.target);
                pending.push_back({n,r.pc,r.target,bool(r.taken),p});
                if(x.miss)drain(1<<30);
                if(n>400000)total+=x.miss;
                if(r.pc==pc&&n>100&&reg[5]&&reg[7]&&reg[6]){
                    auto t=value[5],a=value[7],b=value[6];
                    assert(t<(1ull<<31)&&a<(1ull<<31)&&b<(1ull<<31));
                    assert(reg[64]==n-1&&reg[7]==n-4&&reg[6]==n-3);
                    assert(r.taken==(t<=max(a,b)));
                    assert(a0+b0==2*center);
                    auto offset=a0>center?a0-center:center-a0;assert(offset==8||offset==63992||offset==64000||offset==64008);
                    x.fast=1+(t<=a)*2+(t<=b)*4+(!p)*8;
                    if(n>400000){
                        sites++;wrong+=x.miss;old+=x.miss&&(t<=a);data+=x.miss&&(t<=b);
                        partial+=x.miss&&r.taken;
                    }
                }
            }else pred.TrackOtherInst(r.pc,r.indirect()?2:0,true,r.target);
        }
        if(r.load()||r.store()){
            x.addr=r.ea>>6;
            auto end=(r.ea+r.size-1)>>6;
            assert(x.addr&&end-x.addr<=1);x.line2=end!=x.addr;
            for(u64 line=x.addr;line<=end;++line){
                int&pri=last[line];if(pri&&r.load())parent(pri);
                if(r.store())pri=n;
            }
            if(r.pc==centerPC){
                assert(r.scalar()&&r.dst[0]==5);
                if(n>400000){trig++;step+=r.ea==center+8;}
                center=r.ea;
                x.center=1+((r.ea&63)==0);
            }
            if(r.pc==pc-16)a0=r.ea;
            if(r.pc==pc-12){b0=r.ea;x.data=1;}
            x.latency=r.load()?4:1;
        }
        for(int j=0;j<r.nout;j++)if(r.dst[j]!=65){reg[r.dst[j]]=n;value[r.dst[j]]=r.value[j];}
        assert(out.write((char*)&x,sizeof(x)));
    }
    assert(n==2400000);
    cout<<n<<','<<total<<','<<sites<<','<<wrong<<','<<old<<','<<data<<','<<partial<<','<<trig<<','<<step<<'\n';
}
