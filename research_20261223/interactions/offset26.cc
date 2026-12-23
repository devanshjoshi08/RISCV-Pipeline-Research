// Address oracle ladder. Data source must belong to a preceding (load or store) memory event.
// Candidate generation sees only training older than reference retirement, except for diagnostic oracle choices.
#include "issue26.hh"
using issue::Capture;using issue::Graph;using issue::State;
constexpr int DEP=64,RANKS=4,HISTORY=4;
enum Class {DIRECT,TRANS,OTHER,CSZ};
struct Rel {
    int16_t d=0;
    uint8_t count=0,changes=0;
    void update(I dx,bool changed){
        if(dx>4096||dx< -4096){count=changes=0;return;}
        if(count&&d==dx){count=std::min(255,count+1);changes=std::min(255,int(changes)+int(changed));}
        else{d=dx;count=1;changes=0;}
    }
};
struct Row {
    U last=0;
    Rel ord[RANKS],bag[HISTORY];
    void update(int rank,I d,U target){
        bool changing=target!=last;
        if(rank<RANKS)ord[rank].update(d,changing);
        last=target;
        if(d>4096||d< -4096)return;
        int j=0;
        while(j<HISTORY&&(!bag[j].count||bag[j].d!=d))j++;
        Rel r;
        if(j<HISTORY)r=bag[j];else j=HISTORY-1;
        r.update(d,changing);
        while(j){bag[j]=bag[j-1];--j;}
        bag[0]=r;
    }
};
enum Mode {ZERO,NEAR64,NEAR256,FULL,DR,TR,OTH,HIST,HISTD,ORD1,ORD4,ORDF,ORDD,PRED1,PRED4,PREDF,RETIRED,ALL,MODES};
const char* tags[]={"zero","near64","near256","full","direct","transitive","other","prior4","prior4dyn","ord1","ord4","ord4prior","ord4dyn","pick1","pick4","pick4prior","retired","perfect"};
struct Guess {
    int n=-1;
    int16_t d=0;
    uint8_t run=0,role=0;
    bool correct=false,changed=false,store=false;
    int ready=INT_MAX;
};
struct Group {Guess a[MODES];};
struct Summary {U proposal=0,correct=0,bad=0,early=0,miss=0,ds=0,direct=0,trans=0,other=0,stores=0,same=0,dynamic=0;};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int cut=argc>5?atoi(argv[5]):8;
    int w=argc>6?atoi(argv[6]):6,rob=argc>7?atoi(argv[7]):320,miss=argc>8?atoi(argv[8]):120,penalty=argc>9?atoi(argv[9]):12;
    bool strict=argc>10?atoi(argv[10]):true,fold=argc>11?atoi(argv[11]):true;
    Capture h(argv[1],total,w,rob,miss,penalty,fold);Graph g(h,warm);
    int original=g.run([](int,const auto&,const auto&){return INT_MAX;},strict);
    auto &q=h.q;
    std::vector<Group> groups(h.targets.size());
    std::vector<std::array<uint8_t,DEP>> role(h.targets.size());
    std::vector<int> full(total,-1),direct(total,-1),work;
    for(int k=0;k<h.targets.size();k++){
        int i=h.targets[k],n=q[i].n,old=q[std::max(i-DEP,0)].n;
        work={n};
        for(int j=0;j<work.size();j++){
            int z=work[j];
            for(auto x:h.ops[z].src)if(x>=old&&direct[x]!=n){
                direct[x]=n;if(!h.ops[x].load)work.push_back(x);
            }
        }
        work={n};
        for(int j=0;j<work.size();j++){
            for(auto x:h.ops[work[j]].src)if(x>=old&&full[x]!=n){full[x]=n;work.push_back(x);}
        }
        for(int j=i-1;j>=0&&j>=i-DEP;--j){
            auto &a=q[j];
            role[k][i-j-1]=direct[a.n]==n?DIRECT:full[a.n]==n?TRANS:OTHER;
        }
    }
    struct Item {Row r[CSZ];int stamp[CSZ]{},instances[CSZ]{};};
    std::unordered_map<U,std::unordered_map<U,Item>> model;
    int stamp=0;
    auto access=[&](int k,bool train){
        int i=h.targets[k];auto &t=q[i];auto &it=model[t.pc];
        auto&base=g.t[t.n];++stamp;
        for(int j=i-1;j>=0&&j>=i-DEP;j--){
            auto &a=q[j];if(!a.valid())continue;
            int r=role[k][i-j-1];auto &l=it[a.pc*2+a.write];
            if(l.stamp[r]!=stamp){l.stamp[r]=stamp;l.instances[r]=0;}
            int rank=l.instances[r]++;
            auto &z=l.r[r];I d=t.ea-a.v;
            if(train){z.update(rank,d,t.ea);continue;}
            int ready=std::max(g.t[a.n].r+1,base.d+2);
            auto offer=[&](Mode mode,int val,int c,bool changed,bool pred=false){
                auto &p=groups[k].a[mode];
                if(pred){
                    if(p.n>=0&&p.n<a.n)return;
                }else if(p.ready<=ready)return;
                p={a.n,int16_t(val),uint8_t(c),uint8_t(r),d==val,changed,a.write,ready};
            };
            if(rank<RANKS){
                auto &s=z.ord[rank];
                if(s.count>=cut){
                    if(!rank)offer(PRED1,s.d,s.count,s.changes>=2,true);
                    offer(PRED4,s.d,s.count,s.changes>=2,true);
                    if(r!=OTHER)offer(PREDF,s.d,s.count,s.changes>=2,true);
                    if(d==s.d){
                        if(!rank)offer(ORD1,s.d,s.count,s.changes>=2);
                        offer(ORD4,s.d,s.count,s.changes>=2);
                        if(r!=OTHER)offer(ORDF,s.d,s.count,s.changes>=2);
                        if(s.changes>=2)offer(ORDD,s.d,s.count,true);
                        if(g.t[a.n].c<base.d)offer(RETIRED,s.d,s.count,s.changes>=2);
                    }
                }
            }
            if(d< -4096||d>4096)continue;
            if(!d)offer(ZERO,d,0,false);
            if(std::abs(d)<=64)offer(NEAR64,d,0,false);
            if(std::abs(d)<=256)offer(NEAR256,d,0,false);
            offer(FULL,d,0,false);
            offer(r==DIRECT?DR:r==TRANS?TR:OTH,d,0,false);
            for(auto &b:z.bag)if(b.count>=cut&&b.d==d){
                offer(HIST,d,b.count,b.changes>=2);
                if(b.changes>=2)offer(HISTD,d,b.count,true);
            }
        }
    };
    int commit=0;U eligible=0;
    for(int k=0;k<h.targets.size();k++){
        int n=q[h.targets[k]].n;
        while(commit<k&&g.t[q[h.targets[commit]].n].c<g.t[n].d)access(commit++,true);
        access(k,false);eligible+=n>=warm;
    }
    std::cout<<"program,roi,cut,width,rob,miss,penalty,strict,fold,eligible,mode,ref,cycles,pred,good,bad,early,early_miss,saved,direct,transitive,other,stores,equal,changed\n";
    for(int m=0;m<MODES;m++){
        Summary y;
        auto action=[&](int k,const State&u,const auto&t){
            if(m==ALL)return u.d+2;
            auto &p=groups[k].a[m];if(p.n<0)return INT_MAX;
            int n=q[h.targets[k]].n;int eta=std::max(u.d+2,t[p.n].r+1);
            if(n>=warm){
                ++y.proposal;y.correct+=p.correct;y.bad+=!p.correct;
                int gain=u.addr-std::max(eta,u.raw);
                if(p.correct&&gain>0){
                    y.early++;y.miss+=q[h.targets[k]].miss;y.ds+=gain;
                    y.direct+=p.role==DIRECT;y.trans+=p.role==TRANS;y.other+=p.role==OTHER;
                    y.stores+=p.store;y.same+=!p.d;y.dynamic+=p.changed;
                }
            }
            return p.correct?eta:INT_MAX;
        };
        int cycles=g.run(action,strict);
        std::cout<<argv[2]<<","<<total-warm<<","<<cut<<","<<w<<","<<rob<<","<<miss<<","<<penalty<<","<<strict<<","<<fold<<","<<eligible<<","<<tags[m]<<","<<original<<","<<cycles;
        for(U x:{y.proposal,y.correct,y.bad,y.early,y.miss,y.ds,y.direct,y.trans,y.other,y.stores,y.same,y.dynamic})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
