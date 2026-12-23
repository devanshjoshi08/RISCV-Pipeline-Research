#include "fill26.hh"
using namespace fill;
namespace steer {
enum Projection{EA,LINE,SECTOR,SET,WORD,OFFSET,COUNT};
constexpr int drop[COUNT]={0,6,4,6,4,0};
constexpr U mask[COUNT]={~0ULL,~0ULL,~0ULL,63,255,4095};
constexpr U bit(int k){return U(1)<<k;}
U project(U ea,int k){return (ea>>drop[k])&mask[k];}
struct Vote {
    U value=0;
    int strength=0;
    void take(U v,int c){if(c>strength){value=v;strength=c;}}
};
struct Proposal {
    uint8_t enabled=0,correct=0,any=0,conf_any=0;
    bool has(U keys,bool oracle,int cut)const{
        return keys&(oracle?(cut?conf_any:any):correct);
    }
};
struct Table {
    U last=0,delta=0;
    int seq=0,step=0,pending=0;
    void update(U v,int k){
        U d=(v-last)&mask[k];
        if(seq){
            step=delta==d?std::min(255,step+1):1;
            delta=d;
        }
        seq=last==v?std::min(255,seq+1):1;
        last=v;--pending;assert(pending>=0);
    }
};
struct Rows {Table t[COUNT];};
struct Predict {
    std::unordered_map<U,Rows> ht[4];
    const Capture &h;
    int lag,cut;
    std::vector<Proposal> result;
    void consume(const Ref&r,bool train){
        auto &p=result[r.n];
        Vote best[COUNT];
        for(int j=0;j<4;j++){
            auto &row=ht[j][links::Strong::key(r,j)];
            for(int k=0;k<COUNT;k++){
                U v=project(r.ea,k);
                auto &s=row.t[k];
                if(train){s.update(v,k);continue;}
                ++s.pending;
                auto add=[&](U y,int c){
                    if(!c)return;
                    best[k].take(y,c);
                    // Can any trained candidate from a more precise source provide this projection?
                    U ea=y<<drop[k];
                    if(c>=1)for(int a=0;a<COUNT;a++){
                        if(drop[k]>drop[a])continue;
                        if(mask[k]!=~0ULL && mask[a]==~0ULL)continue;
                        if(project(ea,a)==project(r.ea,a)){
                            p.any|=bit(a);
                            if(c>=cut)p.conf_any|=bit(a);
                        }
                    }
                };
                add(s.last,s.seq);
                add((s.last+U(s.pending)*s.delta)&mask[k],s.step);
            }
        }
        if(!train)for(int k=0;k<COUNT;k++)if(best[k].strength>=cut){
            p.enabled|=bit(k);if(best[k].value==project(r.ea,k))p.correct|=bit(k);
        }
    }
    Predict(const Capture&cap,int l,int threshold):h(cap),lag(l),cut(threshold),result(cap.ops.size()){
        int at=0;
        for(int i=0;i<h.q.size();i++){
            auto &r=h.q[i];if(r.write)continue;
            while(at<i&&h.q[at].n+lag<r.n){
                if(!h.q[at].write)consume(h.q[at],true);++at;
            }
            consume(r,false);
        }
    }
};
struct Mode {std::string label;int index;bool oracle=false,relaxed=false;};
struct Test:Observer {
    const Dataset&d;
    const Config&c;
    const Predict&pred;
    Mode p;int delay;
    U opportunity=0,tries=0,good=0,wrong=0,extra=0,nostack=0,beyond=0,onlyset=0,onlyword=0,onlyline=0;
    Test(const Dataset&ds,const Config&cfg,const Predict&pr,Mode policy,int cycles):d(ds),c(cfg),pred(pr),p(policy),delay(cycles){}
    int latency(U x,int n,int tick,int head) override {
        auto&r=d.h.q[d.h.ops[n].first];if(d.h.ops[n].store||(r.ea>>6)!=((r.ea+r.size-1)>>6))return 4;
        const auto &v=pred.result[n];
        bool allhit=p.index==COUNT,base=p.index<0;
        auto hit=[&](int k){return v.has(bit(k),p.oracle,!p.relaxed);};
        bool ok=allhit||(!base&&hit(p.index));
        bool tryit=ok||(!base&&!p.oracle&&(v.enabled&bit(p.index)));
        if(n>=c.warm){
            opportunity++;
            tries+=tryit;good+=ok;wrong+=tryit&&!ok;
            if(ok&&!hit(EA)){extra++;nostack+=!r.stack;}
            beyond+=ok&&!hit(LINE);
            onlyset+=hit(SET)&&!hit(LINE);
            onlyword+=hit(WORD)&&!hit(SECTOR);
            onlyline+=hit(LINE)&&!hit(EA);
        }
        return ok?delay:4;
    }
};
}
int main(int argc,char**argv){
    assert(argc>=3);Config c;
    int lag=argc>3?atoi(argv[3]):24,cut=argc>4?atoi(argv[4]):8,delay=argc>5?atoi(argv[5]):2;
    if(argc>6)c.total=atoi(argv[6]);if(argc>7)c.warm=atoi(argv[7]);
    Dataset d(argv[1],c);
    steer::Predict pred(d.h,lag,cut);
    std::cout<<"name,roi,lag,cut,delay,mode,cycles,loads,hits,opportunity,tries,good,wrong,extra,nostack,beyond,onlyset,onlyword,onlyline\n";
    Policy ref{"broadcast",ALL,0};
    std::vector<steer::Mode> modes={{"base",-1},{"all",steer::COUNT}};
    for(int oracle:{0,1,2}){
        int k=0;for(std::string name:{"ea","line","sector","set","word","offset"}){
            modes.push_back({(oracle==0?"pick_":oracle==1?"best_":"any_")+name,k++,bool(oracle),oracle==2});
        }
    }
    for(auto &p:modes){
        Kernel core(d,c,ref);steer::Test ext(d,c,pred,p,delay);core.obs=&ext;
        int elapsed=core.run();
        std::cout<<argv[2]<<","<<c.total-c.warm<<","<<lag<<","<<cut<<","<<delay<<","<<p.label<<","<<elapsed;
        for(U x:{core.stats.loads,core.stats.hit,ext.opportunity,ext.tries,ext.good,ext.wrong,ext.extra,ext.nostack,ext.beyond,ext.onlyset,ext.onlyword,ext.onlyline})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
