#include "early26.hh"
using namespace fill;
namespace join {
constexpr int INF=INT_MAX/4;
struct Site{int last[2]={-1,-1};};
struct Match{int x=0,y=0;};
struct Plan{std::string label;int prefix=4,delay=3,arm=128,span=64;bool loops=false,chain=false,filter=true;int turbo=0;};
struct Event{int len=0,natural=0,lead=0;bool nostore=false,armerr=false;};
#define JOIN_COUNTERS(F) F(errors) F(waits) F(stalled) F(pairs) F(predicted) F(verified) F(shared) F(tight) F(longarm) F(armmiss) F(earlier) F(loads) F(misses) F(free) F(timely) F(advantage) F(advantage4) F(groups) F(events) F(events4) F(eventsfree) F(eventsarm) F(duration) F(payback) F(room)
struct Stats{
#define FIELD(x) U x=0;
    JOIN_COUNTERS(FIELD)
#undef FIELD
    void print(const char*name,int roi,int elapsed,const Plan&p)const{
        std::cout<<name<<","<<roi<<","<<p.label<<","<<elapsed;
#define OUT(x) std::cout<<","<<x;
        JOIN_COUNTERS(OUT)
#undef OUT
        std::cout<<"\n";
    }
};
struct Window{
    const Dataset&d;const Config&c;const hint::Index&index;const Kernel&k;
    std::vector<Inst> r;
    std::vector<int> starts;
    Window(const char*file,const Dataset&ds,const Config&cfg,const hint::Index&i,const Kernel&core):
        d(ds),c(cfg),index(i),k(core),r(c.total),starts(c.total,INF){
        iterate26(file,c.total,[&](const V2&v,int n){r[n]=v.r;});
        for(int n=c.warm;n<c.total;n++)if(d.h.ops[n].miss){
            auto &me=k.info[n];
            for(auto &g:index.rows[n].candidates){
                auto &v=k.info[g.n];
                int t=std::max(me.dis+1,v.issued+4);
                if(t<v.out)starts[n]=std::min(starts[n],t);
            }
        }
    }
    Match select(int same,int other,const Plan&p)const{
        // Choose earliest intersection on two already observed arms.
        std::unordered_map<U,int> at;
        for(int j=1;j<=p.arm;j++){
            if(!p.loops&&r[other+j].ip==r[other].ip)break;
            at.emplace(r[other+j].ip,j);
        }
        int best=INF;Match m;
        for(int j=1;j<=p.arm;j++){
            if(!p.loops&&r[same+j].ip==r[same].ip)break;
            auto it=at.find(r[same+j].ip);if(it==at.end())continue;
            int y=it->second,score=j+y;if(score>=best)continue;
            int t=1;while(t<p.prefix&&r[same+j+t].ip==r[other+y+t].ip)t++;
            if(t<p.prefix)continue;
            m={j,y};best=score;
        }
        return m;
    }
    Stats analyze(const Plan&p)const{
        Stats a;
        std::unordered_map<U,Site> sites;
        std::map<std::pair<U,int>,Event> events;
        int latest[256];std::fill_n(latest,256,-1);
        int gap=c.rob+p.arm+p.span+1;
        for(int n=0;n<c.total;n++){
            int train=n-gap;
            if(train>=0&&d.h.ops[train].cond)sites[r[train].ip].last[r[train].tk]=train;
            if(n)for(auto x:r[n-1].dst)if(x&&x!=26)latest[x]=n-1;
            if(n<c.warm||!d.h.ops[n].miss||n+p.arm+p.span>=c.total)continue;
            a.errors++;
            int tick=starts[n];auto &br=k.info[n];
            if(tick==INF&&p.filter)continue;
            if(tick==INF||!p.filter)tick=br.dis+1;
            if(tick>=br.out)continue;
            a.waits++;a.stalled+=br.out-tick;
            auto &z=sites[r[n].ip];
            int same=z.last[r[n].tk],other=z.last[!r[n].tk];
            if(same<0||other<0)continue;
            a.pairs++;
            auto m=select(same,other,p);if(!m.x)continue;
            a.predicted++;
            int j=1;for(;j<=p.arm;j++){
                if(!p.loops&&r[n+j].ip==r[n].ip)break;
                if(r[n+j].ip==r[same+m.x].ip)break;
            }
            if(j>p.arm||r[n+j].ip!=r[same+m.x].ip)continue;
            a.verified++;
            int end=0;
            while(end<p.span&&r[n+j+end].ip==r[other+m.y+end].ip)++end;
            if(end<p.prefix)continue;
            a.shared++;a.tight+=end>=16;
            if(p.turbo>=2)end=p.span;a.longarm+=m.y>32;
            bool corrupt[256]={};bool writes=false,wrong=false;
            auto cross=[&](int beg,int length,bool proxy){
                for(int u=1;u<length;u++){
                    auto &op=d.h.ops[beg+u];writes|=op.store;wrong|=proxy&&op.miss;
                    for(auto x:r[beg+u].dst)if(x&&x!=26)corrupt[x]=true;
                }
            };
            cross(n,j,false);cross(other,m.y,true);
            a.armmiss+=wrong;
            bool found=false;
            int when[256]={};
            for(int x=1;x<256;x++)if(latest[x]>=0)when[x]=k.info[latest[x]].out;
            int start=tick+p.delay; // jump after deciding that the feeder will miss
            int native=br.dis+(m.y-1)/c.width;
            a.earlier+=start<native;
            for(int u=0;u<end;u++){
                int b=n+j+u;auto &v=k.info[b];auto &o=d.h.ops[b];
                int token=start+u/c.width+2;
                bool dep=false;
                for(auto x:r[b].src)if(x&&x!=26){
                    dep|=corrupt[x];token=std::max(token,when[x]);
                }
                for(int st:o.raw)if(st>=0){if(st>n)dep=true;else token=std::max(token,k.info[st].out);}
                if(r[b].br&&dep&&p.turbo==0)break;
                if(p.turbo>=3){dep=false;token=start+u/c.width+2;}
                int delay=v.out-v.issued;
                if(o.load){
                    a.loads++;
                    if(delay>4){
                        a.misses++;
                        if(!dep){
                            a.free++;
                            if(token<br.out&&token<v.issued){
                                int nat=native+u/c.width+2;
                                int lead=std::max(0,nat-token);
                                a.timely++;a.advantage+=lead>0;a.advantage4+=lead>=4;
                                found=true;
                                auto &event=events[{r[b].rd[0]>>6,v.out}];
                                event.len=std::max(event.len,delay-4);
                                event.natural=std::max(event.natural,lead);
                                event.lead=std::max(event.lead,v.issued-token);
                                event.nostore|=!writes;event.armerr|=wrong;
                            }
                        }
                    }
                }
                for(auto x:r[b].dst)if(x&&x!=26){
                    corrupt[x]=dep||(!p.chain&&o.load);
                    when[x]=std::min(INF,token+delay);
                }
                writes|=o.store;
            }
            a.groups+=found;
        }
        a.events=events.size();
        for(auto &[_,ev]:events){
            a.events4+=ev.natural>=4;a.eventsfree+=ev.nostore;a.eventsarm+=ev.armerr;
            a.duration+=ev.len;a.payback+=std::min(ev.len,ev.lead);a.room+=std::min(ev.len,ev.natural);
        }
        return a;
    }
};
}
int main(int argc,char**argv){
    assert(argc>=3);Config c;if(argc>3)c.total=atoi(argv[3]);if(argc>4)c.warm=atoi(argv[4]);
    Dataset d(argv[1],c);hint::Index i(argv[1],d,c);Policy ref{"broadcast",ALL,0};Kernel core(d,c,ref);
    int elapsed=core.run();join::Window w(argv[1],d,c,i,core);
    std::cout<<"name,roi,mode,cycles";
#define NAME(x) std::cout<<"," #x;
    JOIN_COUNTERS(NAME)
#undef NAME
    std::cout<<"\n";
    for(join::Plan p:std::vector<join::Plan>{{"base"},{"atonce",4,0},{"chains",4,3,128,64,false,true},{"loops",4,3,128,64,true,true},{"loose",1,0,256,128,true,true},{"any",4,3,128,64,false,false,false},
        {"through",4,3,128,64,false,true,true,1},
        {"perfect",4,3,128,64,false,true,true,2},
        {"ideal",4,3,128,64,false,true,true,3}}){
        auto a=w.analyze(p);a.print(argv[2],c.total-c.warm,elapsed,p);
    }
}
