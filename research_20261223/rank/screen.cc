// Deliberately optimistic known-input screen. The current exact register mapping,
// flags writer and availability by macro age are treated as observations. Only one
// current data value is accessed. Outcomes and both operands train after fixed lag.
// Selectors use base confidence and lagged per-PC challenger win-loss counters.
#include "examples.h"
#include <algorithm>
#include <array>
#include <cstdio>
#include <cassert>
#include <cinttypes>
#include <cstdlib>
#include <deque>
#include <unordered_map>
#include <map>
#include <utility>
#include <vector>
#include <string>
using namespace std;
using U=uint64_t;
constexpr int NS=64;
enum { BIAS,RAW,HIGH,BDP,PRIOR,MEDIAN,EXTREME,STRIDE,RUN,BRUN,NMODEL };
const char* names[NMODEL]={"bias","known","quant","bdp","last","median","extreme","stride","run","run_no_anchor"};
// Relation fit covers 2 widths, signed and unsigned. Equality has tie priority.
constexpr int NR=20;
int predicate_test(U a,U b,int r){
    if(r>=10)a=uint32_t(a),b=uint32_t(b);
    if(r%10>=6){U sign=U(1)<<(r>=10?31:63);a^=sign;b^=sign;}
    switch(r%10){
        case 0:return a==b;
        case 1:return a!=b;
        case 2:case 6:return a<b;
        case 3:case 7:return a>=b;
        case 4:case 8:return a>b;
        default:return a<=b;
    }
}
struct Guess{int p=-1;U key=0;};
struct Past{U v[2]{};int t=0;};
struct Control{int bias=0,n=0;void learn(bool t){bias=clamp(bias+(t?1:-1),-31,31);n++;}int guess(){return n>=3&&bias?int(bias>0):-1;}};
struct Stride{
    U last=0,step=0;int conf=0;bool any=false;
    void train(U v){if(any){U d=v-last;if(d==step)conf=min(15,conf+1);else if(conf<=1)step=d,conf=1;else --conf;}any=true;last=v;}
    U next(int m){return last+U(m)*step;}
};
struct Record{Example e;int side=-1;int idx=0;array<Guess,NMODEL> g{};int run[2]{};};
struct Site{
    int index=0,trained=0,taken=0,runs[2]{};
    int errors[NR]{},wins[2][NMODEL][3]{};
    Past hist[NS]{};
    Stride stride[2];Control bias;
    unordered_map<U,Control>tab[2][3];
    struct First{U last=0;int yes=0;void add(U x){if(yes&&x!=last)yes--;else yes=min(15,yes+1),last=x;}};
    First start[2][2];
    int best()const{
        int r=min_element(errors,errors+NR)-errors;
        if(trained<16||min(taken,trained-taken)<2||errors[r]*32>min(trained,NS))return -1;
        return r;
    }
    void train(const Record& a){
        auto e=a.e;int side=a.side;
        Past &p=hist[trained%NS];
        for(int j=0;j<NR;j++){
            if(trained>=NS)errors[j]-=predicate_test(p.v[0],p.v[1],j)!=p.t;
            errors[j]+=predicate_test(e.x,e.y,j)!=e.taken;
        }
        p={{e.x,e.y},e.taken};
        ++trained;taken+=e.taken;
        stride[0].train(e.x);stride[1].train(e.y);bias.learn(e.taken);
        for(int t=0;t<=1;t++)if(a.run[t]==0){
            start[t][0].add(e.x);start[t][1].add(e.y);
        }
        if(side<0)return;
        for(int k=RAW;k<=BDP;k++)tab[side][k-RAW][a.g[k].key].learn(e.taken);
        for(int k=0;k<NMODEL;k++)if(a.g[k].p>=0&&a.g[k].p!=e.base){
            auto &w=wins[side][k][e.conf];
            w=clamp(w+(a.g[k].p==e.taken?1:-1),-15,15);
        }
    }
    Record predict(const Example&e,int lag){
        Record a;a.e=e;a.idx=++index;a.run[0]=runs[0];a.run[1]=runs[1];
        bool lx=(e.flags&1)&&e.age_x>=lag,ly=(e.flags&2)&&e.age_y>=lag;
        if(lx==ly)return a;
        int s=a.side=ly?1:0,o=1-s;
        U anchor=s?e.y:e.x;int pending=a.idx-trained;
        auto&g=a.g;g[BIAS].p=bias.guess();
        U prevdiff=stride[0].last-stride[1].last;
        int exponent=anchor?63-__builtin_clzll(anchor):0;
        g[RAW].key=anchor;
        g[HIGH].key=(exponent<<6)+((anchor>>max(0,exponent-5))&63);
        g[BDP].key=prevdiff*11400714819323198485ull+pending;
        for(int k=RAW;k<=BDP;k++)g[k].p=tab[s][k-RAW][g[k].key].guess();
        int r=best();
        if(r<0)return a;
        auto compare=[&](U val){return s?predicate_test(val,anchor,r):predicate_test(anchor,val,r);};
        g[PRIOR].p=compare(stride[o].last);
        int n=min(NS,trained),yes=0;
        for(int i=0;i<n;i++)yes+=compare(hist[i].v[o]);
        if(yes*2!=n)g[MEDIAN].p=yes*2>n;
        if(min(yes,n-yes)*16<=n)g[EXTREME].p=g[MEDIAN].p;
        if(stride[o].conf>=3)g[STRIDE].p=compare(stride[o].next(pending));
        int maj=taken*2>trained;
        auto induction=[&](int j,U&val){
            if(start[maj][j].yes<3||stride[j].conf<3)return false;
            val=start[maj][j].last+stride[j].step*U(a.run[maj]);return true;
        };
        U b=0,c=0;
        if(induction(o,b)){
            g[RUN].p=compare(b);
            if(induction(s,c))g[BRUN].p=s?predicate_test(b,c,r):predicate_test(c,b,r);
        }
        return a;
    }
    void observed(int t){runs[t]++;runs[1-t]=0;}
};
struct Counts{long n=0,bad=0,pred=0,save=0,hurt=0,chosen=0,fixed=0,broke=0,unanimous=0,both=0;
    void update(const Record&a,int k,const Site&s){
        auto &e=a.e;const auto p=a.g[k].p;
        bool wrong=e.base!=e.taken;
        n++;bad+=wrong;
        if(p<0)return;
        pred++;if(p==e.base)return;
        save+=wrong;hurt+=!wrong;
        bool use=s.wins[a.side][k][e.conf]>=3;
        if(use){chosen++;fixed+=wrong;broke+=!wrong;}
        if(k==STRIDE||k==RUN){
            auto q=a.g[BDP].p;unanimous+=wrong&&q!=p;
            both+=wrong&&q==p;
        }
    }
};
int main(int argc,char**argv){
    assert(argc==5);int lag=atoi(argv[3]);int delay=atoi(argv[4]);
    FILE*f=fopen(argv[1],"rb");assert(f);
    unordered_map<U,Site> all;
    deque<Record>queue;
    map<pair<U,int>,Counts> tally;
    Example e;
    while(fread(&e,sizeof e,1,f)==1){
        while(!queue.empty()&&queue.front().e.n+delay<=e.n){
            const auto &a=queue.front();all[a.e.pc].train(a);queue.pop_front();
        }
        Site &s=all[e.pc];
        auto a=s.predict(e,lag);
        if(e.n>=800000&&a.side>=0)for(int k=0;k<NMODEL;k++){
            tally[{0,k}].update(a,k,s);tally[{e.pc,k}].update(a,k,s);
        }
        queue.push_back(a);
        // Correct-path conditional history. Resets are available speculatively after each prediction.
        s.observed(e.taken);
    }
    assert(feof(f));fclose(f);
    for(auto &[key,t]:tally)if(!key.first||t.bad>=10||t.broke>=10)
        printf("%s,%d,%d,0x%" PRIx64 ",%s,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[2],lag,delay,key.first,names[key.second],t.n,t.bad,t.pred,t.save,t.hurt,t.chosen,t.fixed,t.broke,t.unanimous,t.both);
}
