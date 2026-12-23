// Attach later prediction-time provider uses to earlier *physical* allocations.
// Count usage even if a different logical bank or static branch finds the row.
// No latency or correction estimates. All events are baseline executions.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <algorithm>
#include <array>
#include <map>
#include <iostream>
#include <tuple>
#include <bit>
#include <unordered_map>
#include <vector>
#include "ledger.hpp"
using namespace std;
using namespace ledger;
struct Record{
    long writes=0,used=0,same_pc=0,same_bank=0,first_agree=0,first_correct=0,first_adv=0,all_uses=0,raw=0,score=0,last=0;
};
struct Context{
    const Event*x[2][4]{};
    int stamp[2][4]{};
    void push(const Event&e,int p){
        int y=e.flags&1;
        for(int i=3;i;i--)x[y][i]=x[y][i-1],stamp[y][i]=stamp[y][i-1];
        x[y][0]=&e;stamp[y][0]=p;
    }
    int at(int dir,const Event&e,int b,int p)const{
        for(int j=0;j<4&&x[dir][j];j++)
            if(x[dir][j]->keys[b]==e.keys[b])return p-stamp[dir][j];
        return 0;
    }
};
struct Pair{
    I origin=0;
    int uses=0;
    Record*row=nullptr;
};
template<class T> vector<T> load(const char*name){
    FILE*f=fopen(name,"rb");assert(f);
    assert(!fseek(f,0,SEEK_END));long n=ftell(f);assert(n>0&&n%sizeof(T)==0);
    rewind(f);vector<T>v(n/sizeof(T));
    assert(fread(v.data(),sizeof(T),v.size(),f)==v.size());assert(!fclose(f));return v;
}
int group(int b){
    if(b%2==0&&b>=10&&b<=22)--b;
    for(int j=0;j<D;j++)if(slot[j]==b)return j;
    assert(false);return -1;
}
int main(int argc,char**argv){
    assert(argc==5);
    auto events=load<Event>(argv[1]);auto reads=load<Hit>(argv[2]);
    I cut=stoul(argv[4]);
    map<array<int,6>,Record> counts;
    unordered_map<U,Context> recent;
    unordered_map<U,Pair> life;
    I last=0;int p=0;
    for(auto&e:events){
        assert(e.n>last||!p);last=e.n;p++;
        Context&ctx=recent[e.pc];int y=e.flags&1;
        assert(popcount(e.placed)<=2);
        if(e.n>=cut)for(U u=e.placed;u;u&=u-1){
            int b=countr_zero(u),g=group(b);
            int same=ctx.at(y,e,g,p),opp=ctx.at(!y,e,g,p);
            int gap=opp==0?0:opp<=8?1:opp<=32?2:opp<=128?3:opp<=512?4:5;
            bool prefix=opp&&ctx.at(!y,e,0,p);
            bool monotone=false;
            if(opp){
                for(int j=0;j<4&&ctx.x[!y][j];j++){
                    auto&r=*ctx.x[!y][j];
                    if(r.keys[g]!=e.keys[g])continue;
                    monotone=equal(e.keys,e.keys+g+1,r.keys);break;
                }
            }
            auto &row=counts[{b,gap,same>0,prefix,monotone,(int)(e.flags>>8)}];
            row.writes++;
            auto k=(U(e.n)<<6)|b;
            assert(life.emplace(k,Pair{I(p-1),0,&row}).second);
        }
        ctx.push(e,p);
    }
    int i=0;
    for(auto&a:reads){
        if(a.source<cut)continue;
        while(i<(int)events.size()&&events[i].n<a.n)i++;
        assert(i<(int)events.size()&&events[i].n==a.n);
        auto &entry=life.at((U(a.source)<<6)|a.original);
        auto &z=*entry.row;
        auto &e=events[entry.origin];
        bool y=a.kind&1,pred=(a.kind>>1)&1,tage=(a.kind>>2)&1,raw=(a.kind>>3)&1,alt=(a.kind>>4)&1;
        assert(y==bool(events[i].flags&1));
        if(!entry.uses++){
            z.used++;
            z.same_pc+=e.pc==events[i].pc;z.same_bank+=a.provider==a.original;
            z.first_agree+=y==(e.flags&1);z.first_correct+=y==raw;
            z.first_adv+=int(raw==y)-int(alt==y);
        }
        z.all_uses++;z.raw+=int(raw==y)-int(alt==y);z.score+=int(tage==y)-int(alt==y);z.last+=int(pred==y)-int(alt==y);
    }
    for(auto&[label,a]:counts){
        cout<<argv[3];
        for(int t:label)cout<<','<<t;
        cout<<','<<a.writes<<','<<a.used<<','<<a.same_pc<<','<<a.same_bank<<','<<a.first_agree<<','<<a.first_correct<<','<<a.first_adv<<','<<a.all_uses<<','<<a.raw<<','<<a.score<<','<<a.last<<'\n';
    }
}
