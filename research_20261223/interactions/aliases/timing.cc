#include "profile.hh"
#define ALIAS_METRICS(F) F(cycles) F(perfect) F(l1) F(operands) F(changed) F(split) F(inputs) F(loads) F(load_changed) F(branch) F(wrong) F(feed) F(feed_wrong) F(diff) F(diff_wrong) F(newfeed) F(lostfeed) F(difflast) F(missdelay)
struct Result{
#define FIELD(x) U x=0;
    ALIAS_METRICS(FIELD)
#undef FIELD
    void print(const char*suite,const char*name,int roi,const std::string&label,int fold,int drop){
        std::cout<<suite<<","<<name<<","<<roi<<","<<label<<","<<fold<<","<<drop;
#define EMIT(x) std::cout<<","<<x;
        ALIAS_METRICS(EMIT)
#undef EMIT
        std::cout<<"\n";
    }
};
enum Rule{RAW,FULL,BYTE,DWORD};
const char *labels[]={"raw","full","byte","dword"};
struct Time{int out[3]={},ret[3]={};Mask roots=0;};
Result run(Profile&p,int warm,Rule mode,bool drop){
    const auto&d=p.d;auto&ops=p.ops;
    int reg[256][8],raw[256];std::memset(reg,255,sizeof(reg));std::fill_n(raw,256,-1);
    std::vector<Time> t(d.q.size());
    int clock[3]={},front[3]={},dispatch[320][3]={};
    auto spec=[&](unsigned char r){
        auto a=id(r);
        if(mode==RAW||(mode==DWORD&&a.reads!=15))return pin_alias::Spec{r,255,255};
        if(mode==FULL)a.reads=a.writes=255;
        return a;
    };
    Result stats;
    for(int n=0;n<d.q.size();n++){
        auto&r=d.q[n];auto&o=ops[n];auto&u=t[n];bool roi=n>=warm;
        int ready[3];std::copy_n(clock,3,ready);
        for(int z=0;z<3;z++){
            int dis=std::max({front[z],clock[z],n>=6?dispatch[(n-6)%320][z]+1:0,n>=320?t[n-320].ret[z]+1:0});
            clock[z]=dispatch[n%320][z]=dis;
            ready[z]=std::max(dis+2,o.store>=0?t[o.store].out[z]:0);
        }
        bool changed=false;
        auto add=[&](int prev){
            if(prev<0)return;
            if(n-prev<128)u.roots|=t[prev].roots<<(n-prev);
            for(int z=0;z<3;z++)ready[z]=std::max(ready[z],t[prev].out[z]);
        };
        for(int x:r.src)if(x&&x!=26){
            if(drop&&!r.br&&!o.load&&!r.wr[0]&&r.has(x,true)&&gpr(x)&&!r.src[1])continue;
            auto a=spec(x);int part=std::countr_zero(a.reads);
            int first=reg[a.parent][part];bool multi=false;
            add(first);
            if(mode==BYTE||mode==DWORD){
                for(int j=part+1;j<8&&a.reads>>j;j++){
                    if(reg[a.parent][j]!=first){multi=true;add(reg[a.parent][j]);}
                }
            }
            bool c=multi||first!=raw[x];changed|=c;
            if(roi&&gpr(x)){stats.operands++;stats.changed+=c;stats.split+=multi;}
        }
        if(roi){stats.inputs+=changed;stats.loads+=o.load;stats.load_changed+=changed&&o.load;}
        if(o.load)u.roots=1;
        if(o.cond){
            if(mode==RAW)o.base=u.roots;
            if(mode==BYTE)o.canon=u.roots;
            if(roi){
                stats.branch++;stats.wrong+=o.miss;stats.feed+=u.roots!=0;stats.feed_wrong+=o.miss&&u.roots!=0;
                stats.diff+=u.roots!=o.base;stats.diff_wrong+=o.miss&&u.roots!=o.base;
                stats.newfeed+=u.roots!=0&&!o.base;stats.lostfeed+=o.base!=0&&!u.roots;
                stats.difflast+=u.roots!=o.canon;
            }
        }
        for(int z=0;z<3;z++){
            int delay=(z==2&&o.load)?4:o.delay;
            u.out[z]=ready[z]+delay;
            if(o.merger>=0&&z!=2)u.out[z]=std::max(u.out[z],t[o.merger].out[z]);
            u.ret[z]=std::max({u.out[z]+1,n?t[n-1].ret[z]:0,n>=6?t[n-6].ret[z]+1:0});
            if(o.miss&&z!=1)front[z]=u.out[z]+12;
        }
        if(roi&&o.miss)stats.missdelay+=u.out[0]-clock[0];
        for(int x:r.dst)if(x&&x!=26&&!(o.fold&&x==6)){
            raw[x]=n;auto a=spec(x);
            for(int j=0;j<8;j++)if(a.writes&(1<<j))reg[a.parent][j]=n;
        }
    }
    stats.cycles=t.back().ret[0]-t[warm-1].ret[0];
    stats.perfect=t.back().ret[1]-t[warm-1].ret[1];
    stats.l1=t.back().ret[2]-t[warm-1].ret[2];
    return stats;
}
int main(int argc,char**argv){
    assert(argc>=4);int limit=argc>4?atoi(argv[4]):1000000,warm=argc>5?atoi(argv[5]):150000;
    int fold=argc>6?atoi(argv[6]):1,drop=argc>7?atoi(argv[7]):0;
    Data d(argv[1],limit);Profile p(d,fold);
    std::cout<<"suite,name,roi,mode,fold,drop";
#define NAME(x) std::cout<<"," #x;
    ALIAS_METRICS(NAME)
#undef NAME
    std::cout<<"\n";
    for(auto m:{RAW,BYTE,FULL,DWORD}){
        auto a=run(p,warm,m,drop);
        if(m==RAW||m==BYTE)a.difflast=0;
        a.print(argv[3],argv[2],limit-warm,labels[m],fold,drop);
    }
}
