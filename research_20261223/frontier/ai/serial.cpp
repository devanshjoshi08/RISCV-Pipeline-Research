#define RING_LIB
#include "rings.cpp"
// Generous UBM/PCC-like interval-priority controls, not reproductions of file-cache systems.
namespace test{
enum Strategy{LRU,MRU,PROTECT,LINE,LINEQ,LINEX,PCC,PCCQ,PCCX,SPAN,SPANX,RING,TINY,TRIGGER,END};
const char*label[]={"lru","mru16","protect","line","lineq","linex","pcc","pccq","pccx","span","spanx","ring","tiny","trigger"};
struct Previous{int last=0,first=0,period=0;U pc=0;};
struct Training{
    unordered_map<U,Previous>ghost;
    unordered_map<U,int>period;
    Detector d;
    int owner=-1,elapsed=0,pcinterval=0;
    bool dual=false;
    void at(const Ref&a){
        auto&e=ghost[a.line];
        if(!e.first||a.t-e.last>32){
            if(e.first){e.period=a.t-e.first;period[e.pc]=e.period;}
            e.first=a.t;e.pc=a.pc;
        }
        e.last=a.t;
        elapsed=e.period;pcinterval=period[e.pc];
        owner=d.inspect(a);dual=d.live(a.t)>=2;
    }
};
struct Block{
    I line=-1;
    int last=0,phase=0,span=0,owner=-1,gen=0;
    bool hit=false,dirty=false;
};
struct C{
    vector<array<Block,8>>banks;
    Strategy p;int rd=0,wr=0,wb=0;
    explicit C(int kb,Strategy k):banks(kb*2),p(k){}
    I rank(const Ref&a,const Block&b,const Training&x)const {
        int age=a.t-b.last;
        if(b.line==-1)return 1LL<<60;
        if(p==LRU||((p>=SPAN)&&!x.dual))return age;
        if(p==MRU||p==PROTECT||p<SPAN){
            if(age<=16)return -(1LL<<45)+age;
            if(p==MRU)return -age;
            if(p==PROTECT)return b.hit?age:-age+(1LL<<36);
        }
        int len=b.span;
        if(p==RING||p==TINY){
            if(b.owner<0)len=0;
            else {
                auto&r=x.d.ring[b.owner];
                if(!r.live(a.t)||r.generation!=b.gen)len=0;
            }
            if(p==TINY&&len)len=31-__builtin_clz(unsigned(len));
        }
        if(p==TRIGGER)return -age;
        if(p==LINEX||p==PCCX||p==SPANX)if(age>len+32)len=0;
        if(!len)return (1LL<<48)+age;
        if(p==LINEQ||p==PCCQ)len=31-__builtin_clz(unsigned(len));
        return (I(len)<<21)-age;
    }
    void apply(const Ref&a,const Training&x,bool score){
        Block*dest=nullptr;I best=LLONG_MIN;
        bool hit=false;
        for(auto&b:banks[a.line%banks.size()]){
            if(b.line==a.line){dest=&b;hit=true;break;}
            I k=rank(a,b,x);
            if(k>best){best=k;dest=&b;}
        }
        auto&b=*dest;
        if(!hit){
            if(score){rd+=!a.wr;wr+=a.wr;wb+=b.dirty;}
            b=Block{};
        }
        if(hit&&a.t-b.last>32)b.hit=true;
        b.line=a.line;b.last=a.t;b.dirty|=a.wr;
        if(p>=LINE&&p<=LINEX)b.span=x.elapsed;
        else if(p>=PCC&&p<=PCCX)b.span=x.pcinterval;
        else if(x.owner>=0){
            auto&r=x.d.ring[x.owner];
            b.owner=x.owner;b.gen=r.generation;b.span=r.span;
        }
    }
};
void run(int argc,char**argv){
    assert(argc==5);
    int n=atoi(argv[3]),warm=atoi(argv[4]);
    Stream f(argv[1]);Rec r;
    Training x;
    vector<C>cs;
    for(int kb:{32,64})for(int p=0;p<END;++p)cs.emplace_back(kb,Strategy(p));
    for(int i=1;i<=n;++i){
        if(!f.read(r))throw runtime_error("short");
        auto emit=[&](U a,bool wr){
            if(!a)return;
            Ref e{r.pc,I(a>>6),i,wr};x.at(e);
            for(auto&c:cs)c.apply(e,x,i>warm);
        };
        for(U a:r.rd)emit(a,false);
        for(U a:r.wr)emit(a,true);
    }
    for(auto&c:cs)cout<<argv[2]<<','<<c.banks.size()/2<<','<<n-warm<<','<<label[c.p]<<','<<c.rd<<','<<c.wr<<','<<c.wb<<'\n';
}
}
int main(int argc,char**argv){test::run(argc,argv);}
