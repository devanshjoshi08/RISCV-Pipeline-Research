#include "profile.hh"
namespace choose {
enum Mode {BASE,BIM,GSH,ORAB,L1,NEXT,TWO,STRIDE,TEMP,N};
const char*label[]={"tage","bimodal","gshare","oraclebranch","oraclel1","next","two","stride","temporal"};
enum Alias {RAW,BYTE,FULL};
const char*alias[]={"raw","byte","full"};
struct Signal {
    bool bim=false,gs=false;
    int prior[4]={-1,-1,-1,-1};
};
struct Recorder {
    U ea=0,delta=0,last=0;
    int count=0;
    std::unordered_map<U,U> next;
};
struct Fixed {
    std::vector<Signal> hint;
    int issued[N]={},matched[N]={},errors[N]={};
    Fixed(const Profile&p,int warm):hint(p.d.q.size()){
        int bim[16384]={},gs[16384]={};U hist=0;
        auto wrong=[](int &value,bool taken){
            bool miss=(value>=2)!=taken;
            value=std::clamp(value+(taken?1:-1),0,3);return miss;
        };
        std::unordered_map<U,Recorder> streams;
        std::unordered_map<U,int> pending[4];
        for(int n=0;n<p.d.q.size();n++){
            auto&r=p.d.q[n];auto&o=p.ops[n];auto&z=hint[n];
            if(o.cond){
                z.bim=wrong(bim[r.ip%16381],r.tk);
                U hash=r.ip^(r.ip>>14)^(r.ip>>28)^hist;
                z.gs=wrong(gs[hash&16383],r.tk);hist=hist*2+r.tk;
                if(n>=warm){
                    for(int j=0;j<N;j++)errors[j]+=j==BIM?z.bim:j==GSH?z.gs:j==ORAB?false:o.miss;
                }
            }
            for(auto ea:r.rd)if(ea){
                U line=ea>>6;
                for(int a=0;a<4;a++){
                    auto&tab=pending[a];auto it=tab.find(line);
                    if(it==tab.end())continue;
                    if(o.delay>4&&!r.rd[1]&&it->second<n&&it->second+512>=n){
                        z.prior[a]=it->second;
                        if(n>=warm)matched[a+NEXT]++;
                    }
                    tab.erase(it);
                }
                if(r.rd[1])continue;
                auto&stream=streams[r.ip];
                auto add=[&](int policy,U target){
                    if(target==line||!target)return;
                    auto [it,fresh]=pending[policy-NEXT].try_emplace(target,n);
                    if(!fresh&&it->second+512>=n)return;
                    it->second=n;if(n>=warm)issued[policy]++;
                };
                if(!stream.count||stream.last!=line){
                    add(NEXT,line+1);add(TWO,line+2);
                    if(stream.count)stream.next[stream.last]=line;
                    auto it=stream.next.find(line);if(it!=stream.next.end())add(TEMP,it->second);
                }
                U delta=ea-stream.ea;
                if(stream.count>1&&delta==stream.delta&&delta){
                    for(int a=1;a<=16;a++){
                        U target=(ea+delta*a)>>6;
                        if(target!=line){add(STRIDE,target);break;}
                    }
                }
                stream.last=line;stream.ea=ea;stream.delta=delta;stream.count++;
            }
            for(auto ea:r.wr)if(ea)for(auto&tab:pending)tab.erase(ea>>6);
        }
    }
};
// Sensitivity only. V1 records lack opcodes. Interpret a short self-read
// flag-writing ALU register operation followed by a compare and matching
// byte flag materialization as a zero idiom. No claim of unique decoding.
U env(const char*k,U initial){auto v=std::getenv(k);return v?std::strtoull(v,nullptr,0):initial;}
bool suppress(const Data&d,int n,int x,int policy){
    auto&r=d.q[n];if(!policy||r.br||r.rd[0]||r.wr[0]||!r.has(x,true)||!gpr(x)||r.src[1])return false;
    if(policy==1)return true;
    if(policy==4){static U selected=env("DROP_PC",0);return r.ip==selected;}
    if(n+2>=d.q.size()||!r.has(25,true)||id(x).reads<15)return false;
    auto &c=d.q[n+1],&s=d.q[n+2];
    if(c.ip-r.ip<2||c.ip-r.ip>3)return false;
    if(policy==3)return true;
    return c.dst[0]==25&&!c.dst[1]&&!c.has(25)&&!c.has(x)&&
        !s.br&&!s.rd[0]&&!s.wr[0]&&s.src[0]==25&&!s.src[1]&&!s.dst[1]&&
        id(s.dst[0]).reads==1&&id(s.dst[0]).parent==id(x).parent;
}
using Vec=std::array<int,N>;
struct Replay{
    int advanced[N]={};U saved[N]={};
    Vec cycles{};
    Replay(const Profile&p,const Fixed&f,int warm,Alias mapping,int drop,int penalty){
        int reg[256][8];std::memset(reg,255,sizeof(reg));
        Vec clock{},front{},dis[320]={},ret[320]={},origin{};
        std::vector<Vec> out(p.d.q.size()),issue(p.d.q.size());
        U enable=env("MAPPED",~0ULL);
        auto spec=[&](int x){
            auto a=id(x);
            if(mapping==RAW||(a.parent!=x&&!(enable&(1ULL<<a.parent))))return pin_alias::Spec{(unsigned char)x,255,255};
            if(mapping==FULL)a.reads=a.writes=255;
            return a;
        };
        for(int n=0;n<p.d.q.size();n++){
            auto&r=p.d.q[n];auto&o=p.ops[n];auto&h=f.hint[n];
            auto&ready=issue[n];
            for(int j=0;j<N;j++){
                int t=std::max({front[j],clock[j],n>=6?dis[(n-6)%320][j]+1:0,n>=320?ret[n%320][j]+1:0});
                clock[j]=dis[n%320][j]=t;
                ready[j]=std::max(t+2,o.store>=0?out[o.store][j]:0);
            }
            auto wait=[&](int k){
                if(k>=0)for(int j=0;j<N;j++)ready[j]=std::max(ready[j],out[k][j]);
            };
            for(int x:r.src)if(x&&x!=26){
                if(suppress(p.d,n,x,drop))continue;
                auto a=spec(x);int off=std::countr_zero(a.reads);
                auto q=reg[a.parent];wait(q[off]);
                if(mapping==BYTE&&gpr(x))for(int t=off+1;t<8&&a.reads>>t;t++)if(q[t]!=q[t-1])wait(q[t]);
            }
            for(int j=0;j<N;j++){
                int end=ready[j]+(j==L1&&o.load?4:o.delay);
                if(j>=NEXT&&h.prior[j-NEXT]>=0){
                    int trigger=issue[h.prior[j-NEXT]][j]+3;
                    int target=std::max(ready[j]+4,trigger+o.delay);
                    if(target<end){
                        if(n>=warm){advanced[j]++;saved[j]+=end-target;}
                        end=target;
                    }
                }
                if(j!=L1&&o.merger>=0)end=std::max(end,out[o.merger][j]);
                out[n][j]=end;
                ret[n%320][j]=std::max({end+1,n?ret[(n-1)%320][j]:0,n>=6?ret[(n-6)%320][j]+1:0});
                if(n==warm-1)origin[j]=ret[n%320][j];
                if(o.cond&&(j==BIM?h.bim:j==GSH?h.gs:j==ORAB?false:o.miss))front[j]=end+penalty;
            }
            for(int x:r.dst)if(x&&x!=26&&!(o.fold&&x==6)){
                auto a=spec(x);
                for(int t=0;t<8;t++)if(a.writes&(1<<t))reg[a.parent][t]=n;
            }
        }
        for(int j=0;j<N;j++)cycles[j]=ret[(p.d.q.size()-1)%320][j]-origin[j];
    }
};
}
int main(int argc,char**argv){
    assert(argc>=4);int limit=argc>4?atoi(argv[4]):1000000,warm=argc>5?atoi(argv[5]):150000;
    int fold=argc>6?atoi(argv[6]):1,drop=argc>7?atoi(argv[7]):0,penalty=argc>8?atoi(argv[8]):12;
    Data d(argv[1],limit);Profile p(d,fold);choose::Fixed f(p,warm);
    std::cout<<"suite,name,roi,fold,drop,penalty,map,policy,cycles,errors,issued,matched,advanced,saved\n";
    for(auto mode:{choose::RAW,choose::BYTE,choose::FULL}){
        choose::Replay r(p,f,warm,mode,drop,penalty);
        for(int j=0;j<choose::N;j++){
            std::cout<<argv[3]<<","<<argv[2]<<","<<limit-warm<<","<<fold<<","<<drop<<","<<penalty<<","<<choose::alias[mode]<<","<<choose::label[j]<<","
                 <<r.cycles[j]<<","<<f.errors[j]<<","<<f.issued[j]<<","<<f.matched[j]<<","<<r.advanced[j]<<","<<r.saved[j]<<"\n";
        }
    }
}
