#include "../../branches/refbp.h"
#include "../../frontier/trace.hh"
// Upper bound for direct comparisons to a changing operand.
// Older operand values are privileged here and may not be ready on the machine.
struct Operand{
    U pc=0,ea=0,v=0,old=0;
    int i=-1,oldi=-1,store=-1;
    int size=0;
    bool load()const{return size&&i>=0;}
};
struct Sample{
    U pc,cmp;
    Operand x,y;
    int n;
    bool taken,wrong;
};
constexpr int K=16;
static uint32_t tests(U x,U y){
    uint32_t a=x,b=y;
    bool ok[K]={x==y,a==b,x<y,x<=y,int64_t(x)<int64_t(y),int64_t(x)<=int64_t(y),
                a<b,a<=b,int32_t(a)<int32_t(b),int32_t(a)<=int32_t(b),
                !(x&y),!(a&b),(x&y)==y,(a&b)==b,(x&y)==x,(a&b)==a};
    unsigned z=0;for(int k=0;k<K;k++)z|=unsigned(ok[k])<<k;
    return z|((~z)<<K);
}
struct Site{
    unsigned possible=~0U;
    U lastX=0,lastY=0,firstY=0,secondY=0;
    int n=0,t=0,changeX=0,changeY=0,other=0,valid=0,wrong=0;
    void observe(const Sample&q){
        if(!n)firstY=q.y.v;
        if(!other&&q.y.v!=firstY){secondY=q.y.v;other++;}
        if(other&&q.y.v!=firstY&&q.y.v!=secondY)other++;
        if(n){changeX+=lastX!=q.x.v;changeY+=lastY!=q.y.v;}
        lastX=q.x.v;lastY=q.y.v;
        unsigned tmask=tests(q.x.v,q.y.v);
        possible&=q.taken?tmask:~tmask;
        n++;t+=q.taken;
    }
    int code()const{
        if(n<24||min(t,n-t)<3||!possible)return -1;
        for(int j=0;j<K;j++)for(int k:{j,j+K})if(possible&(1u<<k))return k;
        return -1;
    }
};
struct Stats{
    int all=0,wrong=0,both=0,old=0,oldhit=0,stale=0,staleMismatch=0,novel=0,novalue=0,diff=0,exact=0,win=0,lose=0,yready=0;
    void add(const Sample&q,int k){
        all++;wrong+=q.wrong;
        if(k<0)return;
        bool correct=bool(tests(q.x.v,q.y.v)&(1u<<k))==q.taken;
        exact+=correct;
        bool known=q.x.oldi>=0;
        bool interveningStore=q.x.store>=0&&q.x.store>q.x.oldi;
        bool sameValue=known&&q.x.v==q.x.old;
        bool oldCorrect=known&&bool(tests(q.x.old,q.y.v)&(1u<<k))==q.taken;
        if(oldCorrect)win+=q.wrong;else lose+=known&&!q.wrong;
        if(!q.wrong)return;
        both+=q.y.load();
        yready+=q.y.i+32<=q.x.i;
        old+=known;oldhit+=oldCorrect;
        stale+=interveningStore;staleMismatch+=interveningStore&&!oldCorrect;
        novel+=!known;novalue+=!sameValue;
        diff+=!oldCorrect&&(q.x.v==q.y.v||uint32_t(q.x.v)==uint32_t(q.y.v));
    }
    void show(const char*name,const char*mode,int n)const{
        cout<<name<<","<<mode<<","<<n;
        for(int x:{all,wrong,both,old,oldhit,stale,staleMismatch,novel,novalue,diff,exact,win,lose,yready})cout<<","<<x;
        cout<<"\n";
    }
};
int main(int argc,char**argv){
    assert(argc>=4);int count=atoi(argv[3]),warm=count/3;
    Source source(argv[1]);Rec r;Reference bp(64);
    static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
    struct Old{int i=-1;U value=0;};
    unordered_map<U,Old> old[4];unordered_map<U,int> stores;
    Operand reg[Regs],a,b;U cmp=0;bool valid=false;int flags=-1;
    using Tag=array<U,3>;
    map<Tag,Site> sites;vector<Sample> samples;
    int total=0,wrong=0,flagCount=0,flagWrong=0,dual=0,dualWrong=0;
    for(int i=0;i<count;i++){
        assert(source.read(r));
        if(r.br()){
            auto guess=bp.at(Macro{.pc=r.pc,.target=r.target,.type=types[r.kind],.taken=bool(r.taken)},i);
            if(r.kind==3&&i>=warm){
                bool miss=guess.pred!=r.taken;total++;wrong+=miss;
                if(r.nin==1&&r.in[0]==64){
                    flagCount++;flagWrong+=miss;
                    if(valid&&flags>=0&&flags+16>=i){
                        dual++;dualWrong+=miss;
                        if(a.load()&&a.i+256>=i){
                            Sample q{r.pc,cmp,a,b,i,bool(r.taken),miss};
                            samples.push_back(q);sites[{r.pc,cmp,a.pc}].observe(q);
                        }
                    }
                }
            }
        }
        if(r.kind==2)stores[r.ea]=i;
        bool compare=r.alu()&&r.nin==2&&r.nout==1&&r.out[0]==64&&r.in[0]<31&&r.in[1]<31&&r.in[0]!=r.in[1];
        for(int j=0;j<r.nout;j++)if(r.out[j]==64){
            valid=compare;flags=i;
            if(valid){
                cmp=r.pc;a=reg[r.in[0]];b=reg[r.in[1]];
                if(!a.load()||(b.load()&&a.i<b.i))swap(a,b);
                valid=a.i>=0&&b.i>=0;
            }
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]<31){
            auto&x=reg[r.out[j]];x={.pc=r.pc,.ea=r.ea,.v=r.v[j].lo,.i=i};
            if(r.scalarload()){
                x.size=r.size;
                auto&v=old[countr_zero(unsigned(r.size))][r.ea];
                x.oldi=v.i;x.old=v.value;v={i,x.v};
                auto z=stores.find(r.ea);x.store=z==stores.end()?-1:z->second;
            }
        }
    }
    if(argc>4&&string(argv[4])=="sites"){
        struct Detail{int events=0,wrong=0,store=0,old=0,delta=0,xage=0,yage=0;U minx=~U(0),maxx=0,miny=~U(0),maxy=0;U ypc=0;};
        map<Tag,Detail> debug;
        for(auto&q:samples){
            auto&z=debug[{q.pc,q.cmp,q.x.pc}];z.events++;z.wrong+=q.wrong;
            if(q.wrong){
                z.xage+=q.n-q.x.i;z.yage+=q.n-q.y.i;z.delta+=q.y.i<q.x.i;
                z.ypc=q.y.pc;z.minx=min(z.minx,q.x.v);z.maxx=max(z.maxx,q.x.v);z.miny=min(z.miny,q.y.v);z.maxy=max(z.maxy,q.y.v);
                z.old+=q.x.oldi>=0&&q.x.v==q.x.old;z.store+=q.x.store>q.x.oldi;
            }
        }
        cout<<"name,branch,compare,load,other,rule,events,taken,wrong,xage,yage,earlier,old,store,changesX,changesY,minx,maxx,miny,maxy\n";
        for(auto&[key,z]:debug)if(z.wrong>=5){
            auto&s=sites[key];
            cout<<argv[2]<<","<<hex<<key[0]<<","<<key[1]<<","<<key[2]<<","<<z.ypc<<dec<<","<<s.code()<<","<<z.events<<","<<s.t<<","<<z.wrong<<","<<double(z.xage)/z.wrong<<","<<double(z.yage)/z.wrong<<","<<z.delta<<","<<z.old<<","<<z.store<<","<<s.changeX<<","<<s.changeY<<","<<hex<<z.minx<<","<<z.maxx<<","<<z.miny<<","<<z.maxy<<dec<<"\n";
        }
        return 0;
    }
    cout<<"name,mode,n,total,wrong,both,old,oldhit,store,store_bad,fresh,value_changed,miss_equal,exact,win,lose,early\n";
    Stats{total,wrong}.show(argv[2],"all",count-warm);
    Stats{flagCount,flagWrong}.show(argv[2],"flags",count-warm);
    Stats{dual,dualWrong}.show(argv[2],"dual",count-warm);
    map<string,Stats> result;
    for(auto mode:{"direct","class","eq","order","mask","dynamic","dyneq","dynorder","dynmask","rare","newquery"})result[mode]={};
    for(auto&q:samples){
        auto&s=sites[{q.pc,q.cmp,q.x.pc}];int k=s.code();
        result["direct"].add(q,-1);
        if(k<0)continue;
        result["class"].add(q,k);
        string family=k%K<2?"eq":k%K<10?"order":"mask";
        result[family].add(q,k);
        if(s.other>=2&&s.changeY>=8&&s.changeX>=8){
            result["dynamic"].add(q,k);result["dyn"+family].add(q,k);
            if(q.y.v>65535)result["rare"].add(q,k);
            if(family=="eq"&&q.y.i+32<=q.x.i)result["newquery"].add(q,k);
        }
    }
    for(auto&[mode,z]:result)z.show(argv[2],mode.c_str(),count-warm);
}
