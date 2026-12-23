#include "../aliases/profile.hh"
using namespace regcheck;
struct Event{
    int n,branch,cmp,a,b,key,step;
    U x,y,pc;
    bool missed=false;
    int secondary=0,latermiss=0;
    std::array<int,6> follower{};
};
struct Repeat{
    int first=-1,last=-1,unit=0,la=0,lb=0,ab=0;
    U lo=0,hi=0;
    std::vector<Event> vs;
    static int advance(U a,U b,U x,U y){
        U da=x-a,db=y-b;
        if(da>16||db>16||(!da&&!db)||(da&&db&&da!=db))return -1;
        U k=std::max(da,db);
        return std::has_single_bit(k)?k:-1;
    }
    bool follows(const Event&e){
        if(vs.empty()||e.n-last>64||std::max(hi,e.pc)-std::min(lo,e.pc)>128)return false;
        int rise=advance(vs.back().x,vs.back().y,e.x,e.y);
        return rise>=1&&(!unit||unit==rise);
    }
    void add(Event e){
        if(vs.empty()){lo=hi=e.pc;first=e.n;}
        else{
            auto&v=vs.back();
            unit=advance(v.x,v.y,e.x,e.y);
            bool da=v.x!=e.x,db=v.y!=e.y;
            la+=da&&!db;lb+=!da&&db;ab+=da&&db;e.step=da+2*db;
        }
        lo=std::min(lo,e.pc);hi=std::max(hi,e.pc);last=e.n;vs.push_back(e);
    }
};
#ifdef PROBE
#include "engine.hh"
#endif
#define FIELDS(X) X(n) X(cond) X(wrong) X(eligible) X(error) X(runs) X(events) X(la) X(lb) X(ab) X(miss) X(miss2) X(more) X(fused) X(rawmiss) X(rawmiss2) X(sameline) X(delayed) X(missdep) X(newline) X(inside) X(initial) X(start) X(after2) X(after4) X(after8) X(after16) X(steady) X(steadyerr) X(steadynew) X(steadynewerr) X(run64) X(run64err) X(pairhits)
struct Counters{
#define C(x) U x=0;
    FIELDS(C)
#undef C
    void show()const{
#define C(x) std::cout<<","<<x;
    FIELDS(C)
#undef C
    }
};
int main(int argc,char**argv){
    assert(argc>=4);int total=argc>4?atoi(argv[4]):1000000,warm=argc>5?atoi(argv[5]):150000;
    int length=argc>6?atoi(argv[6]):4,needboth=argc>7?atoi(argv[7]):1;
    Data d(argv[1],total);Profile p(d,1);
    std::unordered_map<int,Repeat> groups;
    int latest[256],raw[256];std::fill_n(latest,256,-1);std::fill_n(raw,256,-1);
    std::vector<bool> absent(total,false);
    Counters stats;stats.n=total-warm;
    std::map<U,std::array<int,5>> top;
    int flags=-1,key=-1,a=-1,b=-1;bool skipped=false;
#ifdef PROBE
    Engine engine(p,warm);
#endif
    auto flush=[&](Repeat&w){
        if(int(w.vs.size())>=length&&(!needboth||(w.la&&w.lb))&&w.vs[0].x!=w.vs[0].y){
            if(w.last>=warm)stats.runs++;
#ifdef PROBE
            engine.attach(w);
#endif
            std::set<U> touched;
            int age=0;
            for(auto&e:w.vs){
                bool priorA=touched.contains(e.x>>6),priorB=touched.contains(e.y>>6);
                touched.insert(e.x>>6);touched.insert(e.y>>6);
                if(e.n>=warm){
                    stats.events++;stats.la+=e.step==1;stats.lb+=e.step==2;stats.ab+=e.step==3;
                    stats.miss+=e.missed;stats.miss2+=e.latermiss;stats.more+=e.secondary;
                    stats.fused+=e.a==e.cmp||e.b==e.cmp;
                    stats.rawmiss+=absent[e.n];stats.rawmiss2+=absent[e.n]&&e.missed;
                    stats.sameline+=(e.x>>6)==(e.y>>6);stats.pairhits+=priorA&&priorB;
                    bool delays=p.ops[e.a].delay>4||p.ops[e.b].delay>4;
                    stats.delayed+=delays;stats.missdep+=delays&&e.missed;
                    int errors=e.missed+e.latermiss;
                    if(errors){
                        stats.newline+=errors*(!priorA||!priorB);stats.inside+=errors*(priorA&&priorB);stats.initial+=errors*(age==0);
                        stats.after2+=errors*(age>=2);stats.after4+=errors*(age>=4);stats.after8+=errors*(age>=8);stats.after16+=errors*(age>=16);
                    }
                    if(age>=4){stats.steady++;stats.steadyerr+=errors;stats.steadynew+=!priorA||!priorB;stats.steadynewerr+=(!priorA||!priorB)*errors;}
                    stats.start+=!age;
                    if(w.vs.size()>=64){stats.run64++;stats.run64err+=errors;}
                    auto&line=top[e.pc];line[0]++;line[1]+=errors;line[2]+=d.q[e.n].tk;line[3]=w.unit;line[4]+=(!priorA||!priorB)*errors;
                }
                if(e.n<warm&&e.n+6>=warm){
                    for(int j=0;j<e.secondary;j++)if(e.follower[j]>=warm){
                        int z=p.ops[e.follower[j]].miss;
                        stats.more++;stats.miss2+=z;
                        stats.newline+=z*(!priorA||!priorB);stats.inside+=z*(priorA&&priorB);stats.initial+=z*(age==0);
                        stats.after2+=z*(age>=2);stats.after4+=z*(age>=4);stats.after8+=z*(age>=8);stats.after16+=z*(age>=16);
                        stats.run64err+=z*(w.vs.size()>=64);
                        stats.steadyerr+=z*(age>=4);stats.steadynewerr+=z*(age>=4&&(!priorA||!priorB));
                    }
                }
                age++;
            }
        }
        w=Repeat{};
    };
    for(int n=0;n<total;n++){
        auto&r=d.q[n];auto&o=p.ops[n];
        if(o.cond){
            if(n>=warm){stats.cond++;stats.wrong+=o.miss;}
            if(flags>=0&&n-flags<=5&&a>=0&&b>=0&&n-std::min(a,b)<=256&&r.has(25)){
                if(n>=warm){stats.eligible++;stats.error+=o.miss;}
                absent[n]=skipped;
                Event e{n,n,flags,a,b,key,0,d.q[a].rd[0],d.q[b].rd[0],r.ip,o.miss};
                auto&w=groups[key];
                bool repeat=!w.vs.empty()&&n-w.last<=6&&e.a==w.vs.back().a&&e.b==w.vs.back().b;
                if(repeat){
                    auto&v=w.vs.back();assert(v.secondary<6);v.follower[v.secondary++]=n;v.latermiss+=o.miss;
                }else{
                    if(!w.follows(e))flush(w);
                    w.add(e);
                }
            }
        }
        if(r.has(25,true)){
            flags=n;a=b=key=-1;skipped=false;
            if(!r.br&&!r.wr[0]&&!r.rd[1]&&r.dst[0]==25&&!r.dst[1]){
                int x=r.src[0],y=r.src[1];
                if(r.rd[0]){
                    int best=-1,chosen=0;
                    for(auto x:r.src)if(gpr(x)){
                        int t=latest[id(x).parent];if(t>best&&p.ops[t].load){best=t;chosen=x;}
                    }
                    if(best>=0&&!d.q[best].rd[1]){
                        a=best;b=n;key=id(chosen).parent+65536;skipped=raw[chosen]!=best;
                    }
                }else if(x&&y&&!r.src[2]&&gpr(x)&&gpr(y)&&id(x).parent!=id(y).parent){
                    if(id(x).parent>id(y).parent)std::swap(x,y);
                    int u=latest[id(x).parent],v=latest[id(y).parent];
                    if(u>=0&&v>=0&&p.ops[u].load&&p.ops[v].load&&!d.q[u].rd[1]&&!d.q[v].rd[1]){
                        a=u;b=v;key=(id(x).parent<<8)+id(y).parent;skipped=raw[x]!=u||raw[y]!=v;
                    }
                }
            }
        }
        for(int x:r.dst)if(x){raw[x]=n;latest[id(x).parent]=n;}
    }
    for(auto&[k,w]:groups)flush(w);
#ifdef PROBE
    engine.run(argv[3],argv[2]);return 0;
#endif
    std::cout<<"suite,name,length,both";
#define C(x) std::cout<<"," #x;
    FIELDS(C)
#undef C
    for(int i=0;i<4;i++)std::cout<<",pc"<<i<<",visits"<<i<<",error"<<i<<",taken"<<i<<",unit"<<i<<",cold"<<i;
    std::cout<<"\n"<<argv[3]<<","<<argv[2]<<","<<length<<","<<needboth;
    stats.show();
    for(int i=0;i<4;i++){
        if(top.empty()){std::cout<<",0,0,0,0,0,0";continue;}
        auto best=std::max_element(top.begin(),top.end(),[](const auto&a,const auto&b){return a.second[1]<b.second[1];});
        std::cout<<",0x"<<std::hex<<best->first<<std::dec;for(auto x:best->second)std::cout<<","<<x;
        top.erase(best);
    }
    std::cout<<"\n";
}
