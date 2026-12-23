#include "fill26.hh"
using namespace fill;
namespace sec {
struct Epochs {
    std::vector<int> version;
    Epochs(const Dataset &d):version(d.h.ops.size(),-1) {
        std::unordered_map<U,int> last;
        for(const auto&r:d.h.q){
            if(r.write){
                for(U x=r.ea>>6;x<=(r.ea+r.size-1)>>6;++x)last[x]=r.n+1;
            }
            else if(!d.h.ops[r.n].store&&(r.ea>>6)==((r.ea+r.size-1)>>6))version[r.n]=last[r.ea>>6];
        }
    }
};
enum Rule {NORMAL,L0,COVER,QUEUE16,WIN16,WIN32,WIN64,EACH};
struct Option {std::string name;Rule rule;int lines=0,delay=2,shift=6;};
struct L0Entry {U line=0;int version=-1;};
struct Line {
    int lastwrite=0;
    std::vector<int> loads;
};
#define COUNTERS(F) F(eligible) F(served) F(l0) F(own) F(exact) F(q16) F(win16) F(win32) F(win64) F(diff16) F(diff32) F(diff64) F(chain16) F(hot16) F(stack16) F(only16)
struct Sector:Observer {
#define FIELD(x) U x=0;
    COUNTERS(FIELD)
#undef FIELD
    const Dataset &d;
    const Config &c;
    const Epochs &e;
    Option p;
    std::vector<int> requested;
    std::vector<L0Entry> l0c;
    std::unordered_map<U,Line> lines;
    Sector(const Dataset &ds,const Config &cfg,const Epochs &ep,Option opt):
       d(ds),c(cfg),e(ep),p(opt),requested(c.total,-1){
        l0c.reserve(p.lines+1);
        lines.reserve(c.total/12);
    }
    const Ref& ref(int n) const{return d.h.q[d.h.ops[n].first];}
    void write(U line,int n,int tick) override {
        auto &s=lines[line];
        s.lastwrite=tick;s.loads.clear();
        std::erase_if(l0c,[&](auto &x){return x.line>>(6-p.shift)==line;});
    }
    void request(int n,int tick) override {
        if(e.version[n]>=0)requested[n]=tick;
    }
    void completed(int n,int tick) override {
        if(requested[n]<0)return;
        U x=ref(n).ea>>6;
        auto &s=lines[x];
        if(s.lastwrite>=requested[n])return; // conservatively reject same-cycle stores
        auto &v=s.loads;
        if(v.size()>=64){
            // Out-of-order completion can be displaced by at most c.rob macros.
            int drop=n-c.rob-128;
            v.erase(std::remove_if(v.begin(),v.end(),[&](int k){return k<drop;}),v.end());
        }
        v.push_back(n);
        if(p.lines){
            const auto&r=ref(n);
            for(U key=r.ea>>p.shift;key<=(r.ea+r.size-1)>>p.shift;key++){
                std::erase_if(l0c,[&](auto &k){return k.line==key;});
                if(l0c.size()==p.lines)l0c.pop_back();
                l0c.insert(l0c.begin(),{key,e.version[n]});
            }
        }
    }
    int latency(U x,int n,int tick,int head) override {
        int epoch=e.version[n];
        if(epoch<0)return 4;
        auto &r=ref(n);
        bool l=false,b=false,m=false,q=false,h=false,w=false,a=false;
        if((r.ea>>p.shift)==((r.ea+r.size-1)>>p.shift))
            for(auto &k:l0c)if(k.line==(r.ea>>p.shift)&&k.version==epoch){l=true;break;}
        auto &s=lines[x];
        bool fits16=(r.ea>>4)==((r.ea+r.size-1)>>4);
        bool fits32=(r.ea>>5)==((r.ea+r.size-1)>>5);
        bool fastchain=false,samepc=false;
        for(auto j=s.loads.rbegin();j!=s.loads.rend();++j){
            int k=*j;if(k>=n||e.version[k]!=epoch)continue;
            bool live=k>=head,win=n-k<=128;
            if(!live&&!win)continue;
            auto &src=ref(k);
            bool inside=src.ea<=r.ea&&src.ea+src.size>=r.ea+r.size;
            bool s16=fits16&&(src.ea>>4)<=(r.ea>>4)&&((src.ea+src.size-1)>>4)>=(r.ea>>4);
            bool s32=fits32&&(src.ea>>5)<=(r.ea>>5)&&((src.ea+src.size-1)>>5)>=(r.ea>>5);
            if(live)q|=s16;
            if(win){
                b|=inside;m|=src.ea==r.ea&&src.size==r.size;
                h|=s16;w|=s32;a=true;
                if(s16){
                    samepc|=src.pc==r.pc;
                    for(int z:d.h.ops[n].src)fastchain|=z==k;
                }
            }
        }
        bool get=l;
        switch(p.rule){
            case NORMAL:get=false;break;
            case COVER:get|=b;break;
            case QUEUE16:get|=q;break;
            case WIN16:get|=h||b;break;
            case WIN32:get|=w||b;break;
            case WIN64:get|=a;break;
            case EACH:get=true;break;
            case L0:break;
        }
        if(n>=c.warm){
            eligible++;served+=get;l0+=l;own+=b;exact+=m;q16+=q;win16+=h;win32+=w;win64+=a;
            diff16+=h&&!l&&!b;diff32+=w&&!l&&!b;diff64+=a&&!l&&!b;
            if(h&&!l&&!b){chain16+=fastchain;hot16+=samepc;stack16+=r.stack;only16+=!q;}
        }
        return get?p.delay:4;
    }
};
}
int main(int argc,char**argv){
    assert(argc>=3);Config c;
    int *params[]={&c.total,&c.warm,&c.width,&c.rob,&c.mshrs,&c.l2,&c.llc,&c.dram,&c.loads,&c.penalty,&c.forward,&c.rfo,&c.fold};
    for(int i=3;i<argc;i++)*params[i-3]=atoi(argv[i]);
    assert(c.rfo);
    Dataset d(argv[1],c);sec::Epochs ep(d);
    Policy base{"broadcast",ALL,0};
    std::vector<sec::Option> modes={{"base",sec::NORMAL,8},{"l0_4",sec::L0,4},{"l0_8",sec::L0,8},{"l0_16",sec::L0,16},{"l0_32",sec::L0,32},
     {"sector8",sec::L0,8,2,4},{"sector16",sec::L0,16,2,4},{"sector32",sec::L0,32,2,4},
     {"sector16_bytes",sec::COVER,16,2,4},{"sector16_win16",sec::WIN16,16,2,4},
     {"bytes",sec::COVER},{"queue16",sec::QUEUE16},{"win16",sec::WIN16},{"bytes_l0",sec::COVER,8},{"win16_l0",sec::WIN16,8},{"win32_l0",sec::WIN32,8},{"win64_l0",sec::WIN64,8},{"all",sec::EACH}};
    std::cout<<"name,roi,mode,cycles,loads,hits";
#define NAME(x) std::cout<<"," #x;
    COUNTERS(NAME)
#undef NAME
    std::cout<<"\n";
    for(auto p:modes){
        Kernel core(d,c,base);
        sec::Sector ext(d,c,ep,p);core.obs=&ext;
        int cycles=core.run();
        std::cout<<argv[2]<<","<<c.total-c.warm<<","<<p.name<<","<<cycles<<","<<core.stats.loads<<","<<core.stats.hit;
#define PRINT(x) std::cout<<","<<ext.x;
        COUNTERS(PRINT)
#undef PRINT
        std::cout<<"\n";
    }
}
