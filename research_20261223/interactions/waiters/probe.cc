#include "fill26.tmp"
#include <iostream>
using namespace std;
using namespace audit;
// Allocation policy pilot. Query only at baseline fill time. Train on first
// postfill hit or baseline eviction. Unrestricted feedback from LRU is optimistic.
struct Scores {
    int good=0,bad=0;
    void observe(bool dead){
        if(good+bad>=64){good/=2;bad/=2;}
        if(dead)good++;else bad++;
    }
};
struct Cell {
    U hits=0,writes=0,installs=0,bypass=0,avoided=0,saved=0,outside=0,extra=0,extraWrite=0,bytes=0;
    int next4=0,closed=0,dead=0,selected=0,same=0,full=0,reuse=0,laterWr=0;
    Cache<64,8> replay;
    void report()const{
        cout<<','<<installs<<','<<closed<<','<<dead<<','<<next4<<','<<same<<','<<full<<','<<reuse<<','<<laterWr
            <<','<<bypass<<','<<avoided<<','<<outside<<','<<saved<<','<<extra<<','<<extraWrite<<'\n';
    }
};
int main(int argc,char**argv){
    assert(argc>=5);fill::Config c;c.total=atoi(argv[3]);c.warm=atoi(argv[4]);
    fill::Dataset data(argv[1],c);fill::Policy p{"all",fill::ALL,0};fill::Kernel k(data,c,p);Events log;k.log=&log;
    int ticks=k.run();
    array<string,7> modes={"pc","count","offset","time","merged","foot","suffix"};
    using Keys=array<U,7>;
    vector<Keys> keys(log.arrivals.size());
    vector<bool> trained(log.arrivals.size(),false);
    array<unordered_map<U,Scores>,7> tables{};
    array<int,3> penalties={1,4,16};
    int bucket=2+modes.size()*penalties.size();
    vector<Cell> cells(bucket);
    auto train=[&](int id,bool dead){
        if(id<0||!log.arrivals[id].eligible()||trained[id])return;
        trained[id]=true;
        for(int j=0;j<(int)modes.size();j++)tables[j][keys[id][j]].observe(dead);
    };
    int total=0;
    for(auto&v:log.events){
        auto&r=log.arrivals[v.id];
        bool roi=v.n>=c.warm;
        unsigned bypass=0;
        if(v.fill){
            total+=roi;
            if(r.eligible()){
                U base=links::mix(r.pc);
                U pos=countr_zero(r.start)/8;
                U age=r.wait<20?0:r.wait<80?1:2;
                U count=r.count>4?4:r.count;
                U coverage=min(7,(popcount(r.mask)-1)/8);
                U suffix=0;
                for(int x=0;x<8;x++)suffix|=U((r.mask>>(8*x)&255)!=0)<<x;
                U common=base^(age<<3)^pos;
                keys[v.id]={base,base^count,base^pos,common,common^(count<<5)^(U(r.diverse)<<9),common^(coverage<<5),common^(suffix<<5)};
                if(!r.uses&&r.out)bypass|=2;
                for(int j=0;j<(int)modes.size();j++){
                    auto&s=tables[j][keys[v.id][j]];
                    for(int b=0;b<3;b++)if(s.good>=4&&s.good>penalties[b]*s.bad)
                        bypass|=1u<<(2+j*3+b);
                }
            }
            train(v.retired,true);
        }else train(v.id,false);
        for(int i=0;i<bucket;i++){
            auto &z=cells[i];bool hit=z.replay.hit(r.line);
            if(!i)assert(hit!=v.fill);
            if(v.fill&&roi&&r.eligible()){
                z.installs++;
                bool closed=r.out||r.uses;
                z.closed+=closed;
                if(closed&&!r.uses){
                    z.dead++;z.same+=r.count>1;z.full+=r.mask==~0ULL;
                }
                z.next4+=r.next&&r.next-r.now<=4;
                z.reuse+=r.uses>0;z.laterWr+=r.writes>0;
            }
            if(hit||!(bypass&(1u<<i)))z.replay.access(r.line);
            else if(roi){z.bypass++;z.avoided+=!r.uses&&r.out;z.outside+=!r.out&&!r.uses;}
            if(!roi)continue;
            if(hit&&v.fill)z.saved++;
            if(!hit&&!v.fill){z.extra++;z.extraWrite+=v.write;}
        }
    }
    cout<<"name,roi,cycles,fills,mode,penalty,eligible,closed,dead,next4,multiDead,fullDead,reused,store,bypass,correct,censored,saved,extra,extraWrite\n";
    for(int i=0;i<bucket;i++){
        cout<<argv[2]<<','<<c.total-c.warm<<','<<ticks<<','<<total<<','<<(i==0?"lru":i==1?"ideal":modes[(i-2)/3])<<','<<(i<2?0:penalties[(i-2)%3]);
        cells[i].report();
    }
}
