#pragma once
#include "model.hh"
namespace cut{
struct Score{
    double miss=0,slow=0,costly=0,yield=0,age=0,risk=0,delayrisk=0;
    void add(const Score&s){miss+=s.miss;slow+=s.slow;costly+=s.costly;yield+=s.yield;age+=s.age;risk+=s.risk;delayrisk+=s.delayrisk;}
    void normalize(double n){miss/=n;slow/=n;costly/=n;yield/=n;age/=n;risk/=n;delayrisk/=n;}
    void mul(double n){miss*=n;slow*=n;costly*=n;yield*=n;age*=n;risk*=n;delayrisk*=n;}
};
static Score labels(const Event&e){
    return {double(e.miss),double(e.res>=16),double(e.cost>=16),double(e.miss?e.delayed:0),double(e.miss?max(0,e.res-2):0),double(e.miss?0:e.cost),double(e.miss?0:e.res+10)};
}
struct Row{
    Score sum{};
    int count=0;
    void train(const Score&s){++count;sum.add(s);}
};
using Dict=unordered_map<U,Row>;
enum Features{CONF,PC,DIRECTION,CF,SCORE,H4,H12,H24,RECENT,REPEAT,ROB,AGE,READY,REGA,PC1,PC2,TREE,DEPTH,EST,CHAIN,REAL,REALPC,COUNT};
const char*feat[]={"confidence","pc","direction","cf","score","history4","history12","history24","recent","repeat","rob","age","ready","rega","src1","src2","ancestry","depth","estimate","chain","actual","actualpc"};
using Attr=array<U,COUNT>;
static Attr features(const Event&e){
    U pc=scramble(e.pc),cd=pc^e.pred,cf=cd^(e.confidence<<1);
    U score=bucket(abs(e.score)),cls=e.pred|(e.confidence<<1)|(score<<3);
    U set=bucket(e.active),age=e.age,ready=e.ready,repeat=bucket(e.prev),recent=bucket(e.elapsed);
    U depth=bucket(e.depth),mem=bucket(e.mem),lead=bucket(e.lead),res=bucket(e.res);
    return {
        cls,pc,cd,cf,cf^(score<<3),
        cf^((e.history&15)<<3),cf^((e.history&4095)<<3),cf^((e.history&0xffffff)<<3),
        cf^(recent<<3),cf^(repeat<<3),cf^(set<<3),cf^(age<<3),cf^(ready<<3),
        cls|(age<<8)|(ready<<14)|(set<<18),
        cf^rotl(e.direct,17),cf^rotl(e.second,17),cf^rotl(e.ancestry,17),
        cf^(depth<<3)^(mem<<7),cf^(lead<<3),cls|(depth<<8)|(mem<<12)|(lead<<16),
        cls|(res<<8),cf^(res<<3)};
}
struct Predictor{
    Dict model[COUNT]; Row all;
    void train(const Event&e){
        auto a=features(e);auto y=labels(e);all.train(y);
        for(int k=0;k<COUNT;++k)model[k][a[k]].train(y);
    }
    Score prior()const{auto s=all.sum;s.normalize(max(1,all.count));return s;}
    Score blend(const Attr&a,Score base,int first,int end,double strength)const{
        double mass=strength;
        base.mul(strength);
        for(int k=first;k<end;++k){
            auto it=model[k].find(a[k]);
            if(it==model[k].end())continue;
            auto&row=it->second;
            double w=min(1.,128./row.count);auto sum=row.sum;sum.mul(w);
            base.add(sum);mass+=w*row.count;
        }
        base.normalize(mass);return base;
    }
};
struct Test{
    Event*e;
    Score score[7];
};
static vector<Test>learn(Graph&g,int warm){
    Predictor p;
    for(auto&e:g.events)if(e.i<warm)p.train(e);
    vector<Test>result;
    for(auto&e:g.events)if(e.i>warm&&e.i<g.n){
        Test t{};t.e=&e;
        auto a=features(e);
        t.score[0]=p.blend(a,p.prior(),CONF,PC,32);
        t.score[1]=p.blend(a,t.score[0],PC,DIRECTION,32);
        Score s=p.blend(a,t.score[1],DIRECTION,CF,16);
        s=p.blend(a,s,CF,SCORE,12);
        s=p.blend(a,s,SCORE,H12,32);
        t.score[2]=p.blend(a,s,H12,RECENT,48);
        t.score[3]=p.blend(a,t.score[2],RECENT,READY,128);
        t.score[4]=p.blend(a,t.score[3],READY,PC1,64);
        t.score[5]=p.blend(a,t.score[4],PC1,REAL,160);
        t.score[6]=p.blend(a,t.score[5],REAL,COUNT,64);
        result.push_back(t);
    }
    return result;
}
struct Rank{double score;U tie;int j;};
void evaluate(Graph&g,const char*name,int warm){
    auto test=learn(g,warm);
    long totalGain=0,totalMiss=0,totalLate=0,totalCostly=0;
    for(auto&t:test){
        auto&e=*t.e;
        totalGain+=e.miss?e.delayed:0;totalMiss+=e.miss;totalLate+=e.res>=16;totalCostly+=e.cost>=16;
    }
    int elapsed=g.times[g.n].ret-g.times[warm].ret;
    const char*groups[]={"confidence","pc","front","age","ready","graph","timing","actualage","actualimpact","oracle"};
    const char*targets[]={"utility","mistake","duration","critical","late"};
    for(int group=0;group<10;++group)for(int target=0;target<5;++target){
        if(group>=7&&target>0)continue;
        if(group!=2&&group!=4&&group!=5&&target>0)continue;
        vector<Rank>queue;queue.reserve(test.size());
        for(int i=0;i<int(test.size());++i){
            auto&t=test[i];auto&e=*t.e;
            double score=0;
            if(group<=6){
                auto&x=t.score[group];
                score=target==0?x.yield:target==1?x.miss:target==2?x.age:target==3?x.costly:x.slow;
            }else if(group==7)score=t.score[4].miss*max(0,e.res-2);
            else if(group==8)score=t.score[4].miss*e.delayed;
            else score=e.miss?e.delayed:0;
            queue.push_back({score,scramble(e.i),i});
        }
        sort(queue.begin(),queue.end(),[](auto&a,auto&b){return a.score!=b.score?a.score>b.score:a.tie>b.tie;});
        int begin=0;long sum=0,miss=0,late=0,costly=0;
        vector<unsigned char>actions(g.n+1);
        for(int frac:{2,10,25}){
            int end=queue.size()*frac/100;
            for(int k=begin;k<end;++k){
                auto&e=*test[queue[k].j].e;
                sum+=e.miss?e.delayed:0;miss+=e.miss;
                late+=e.res>=16;costly+=e.cost>=16;
                if(e.miss)actions[e.i]=3;
            }
            int joint=-1;
            if(frac==10&&target==0&&(group==2||group==4||group==5||group==9))
                joint=g.times[g.n].ret-g.run(g.n,actions);
            cout<<name<<','<<groups[group]<<','<<targets[target]<<','<<frac<<','<<test.size()<<','<<totalMiss<<','<<totalLate<<','<<totalCostly<<','<<totalGain<<','<<elapsed<<','<<end<<','<<miss<<','<<late<<','<<costly<<','<<sum<<','<<joint<<'\n';
            begin=end;
        }
    }
}
}
