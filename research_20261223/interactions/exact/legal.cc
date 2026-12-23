#include "../../branches/timing.h"
#include "../../memory/cbp.h"
#include "../flags/family.hh"
#include <bit>
using namespace std;
struct Word{u32 done=UINT32_MAX;u64 val=0;};
struct Comp{
    fam::Case input;
    u32 latest=0;
    bool valid=false;
};
struct Fact{
    u64 flags=0;
    bool nzcv=false;
    bool test(int c)const{
        if(nzcv)return fam::test(c,int(flags));
        if(c<128)return bool((flags>>(c>>1))&1)^bool(c&1);
        return bool(c&1)^((c<130?flags&UINT32_MAX:flags)==0);
    }
};
struct Site{
    vector<int> keys;
    vector<fam::Rule> operations;
    int pos=0,neg=0,n=0;
    bool stable=false;
    void train(Fact q,bool t,const Comp* c){
        if(!n){
            for(int i=0;i<(q.nzcv?14:132);i++)keys.push_back(i);
            if(c){
                int nx=c->input.count;
                for(int i=nx==1?0:-1;i<(nx==1?32:0);i++)
                    for(bool w:{false,true})for(bool add:{false,true})for(bool swap:{false,true}){
                        if(swap&&(i>=0||add))continue;
                        operations.push_back({14,-1,i,w,add,swap});
                    }
            }
        }
        ++n;pos+=t;neg+=!t;
        erase_if(keys,[&](int i){return q.test(i)!=t;});
        if(c)erase_if(operations,[&](auto&op){return u64(op.calc(c->input))!=q.flags;});
        stable=n>=32&&pos>=2&&neg>=2&&keys.size()&&(!c||operations.size());
    }
    int eval(Fact q,const Comp* c)const{
        if(!stable)return -3;
        int result=-1;
        auto vote=[&](Fact r){
            for(int k:keys){
                int p=r.test(k);
                if(result!=-1&&result!=p)return false;
                result=p;
            }
            return true;
        };
        if(c){for(auto&r:operations)if(!vote(Fact{u64(r.calc(c->input)),true}))return -2;}
        else if(!vote(q))return -2;
        return result;
    }
};
struct Score{u64 total=0,miss=0,t=0,m=0,attempt=0,fix=0,breaks=0,wrr=0,flagconflict=0;
    void add(const Site&s, Fact q,const Comp* c, const Timed&e){
        total++;miss+=e.miss();if(!s.stable)return;
        t++;m+=e.miss();
        int y=s.eval(q,c);if(y<0)return;
        attempt++;
        bool wrong=y!=int(e.taken());
        fix+=!wrong&&e.miss();breaks+=wrong&&!e.miss();wrr+=wrong&&e.miss();
        if(c){
            bool bad=false;for(auto&r:s.operations)bad|=u64(r.calc(c->input))!=q.flags;
            flagconflict+=bad;
        }
    }
};
int main(int argc,char**argv){
    assert(argc==6);Reader rdr(argv[1],160u<<20);
    constexpr int N=2400000;Word reg[66];reg[65]={0,0};
    u64 cond=0,miss=0,cost=0,expected=0;
    unordered_map<u64,Site> tables[3];
    Score s[3],all[3];
    Inst a;Timed e;u32 delayed=0;
    Comp prev;
    for(u32 i=1;i<=N;i++){
        assert(rdr.next(a));
        if(a.pc!=expected){fill_n(reg,65,Word{});prev={};}
        expected=a.branch()?a.target:a.pc+4;
        u32 done=0;
        do{assert(fread(&e,sizeof(e),1,stdin)==1&&e.pc==a.pc);done=max(done,e.x());}while(!e.end());
        if(i<=300000)delayed=max(delayed,done);
        if(i>400000)assert(delayed+1<e.f());
        if(a.type==3){
            if(i>400000){cond++;miss+=e.miss();cost+=e.cost;}
            assert(e.taken()==a.taken);
            if(a.nin==1&&reg[a.src[0]].done!=UINT32_MAX&&(a.src[0]<31||a.src[0]==64)){
                auto w=reg[a.src[0]];bool flags=a.src[0]==64;
                if(flags)assert(w.val<16);
                Fact q{w.val,flags};
                for(int z=flags?1:0;z<=(flags&&prev.valid?2:int(flags));z++){
                    const Comp* c=z==2?&prev:nullptr;auto& t=tables[z][a.pc];
                    if(i<=300000)t.train(q,a.taken,c);
                    else if(i>400000){
                        all[z].add(t,q,c,e);
                        bool ready=w.done<e.f();
                        if((z!=2&&ready)||(z==2&&!ready&&prev.latest+2<=e.f()))s[z].add(t,q,c,e);
                    }
                }
            }
        }
        prev={};
        if(a.type==0&&a.nout==1&&a.dst[0]==64&&(a.nin==1||a.nin==2)){
            auto& v=prev;v.valid=true;v.input.count=a.nin;
            for(u32 j=0;j<a.nin;j++){
                int x=a.src[j];auto w=reg[x];
                if((x>=31&&x!=65)||w.done==UINT32_MAX)v.valid=false;
                v.latest=max(v.latest,w.done);(j?v.input.b:v.input.a)=w.val;
            }
        }
        for(u32 j=0;j<a.nout;j++)if(a.dst[j]!=65)reg[a.dst[j]]={done,a.value[j]};
    }
    assert(!rdr.next(a)&&fgetc(stdin)==EOF&&feof(stdin)&&!ferror(stdin));
    assert(cond==strtoull(argv[3],nullptr,10)&&miss==strtoull(argv[4],nullptr,10)&&cost==strtoull(argv[5],nullptr,10));
    cout<<"name,label,ready,cond,errors,total,miss,trained,trained_miss,unanimous,fix,breaks,still_wrong,flags_conflict\n";
    for(int z=0;z<3;z++)for(int k:{0,1}){
        auto& v=(k?s:all)[z];
        cout<<argv[2]<<","<<z<<","<<k<<","<<cond<<","<<miss<<","<<v.total<<","<<v.miss<<","<<v.t<<","<<v.m<<","<<v.attempt<<","<<v.fix<<","<<v.breaks<<","<<v.wrr<<","<<v.flagconflict<<"\n";
    }
}
