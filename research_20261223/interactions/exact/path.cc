#include "../../branches/timing.h"
#include "../../memory/cbp.h"
using namespace std;
struct Rec{
    u32 id=0,done=UINT32_MAX;
    bool operator==(const Rec&)const=default;
};
struct Pair{
    Rec a{0,0},b{0,0};
    bool valid=false;
    bool any(Rec r)const{return a==r||b==r;}
    bool same(Pair y)const{return a==y.a&&b==y.b;}
    bool shared(Pair y,u32 cut)const{
        return (a.done>cut&&y.any(a))||(b.done>cut&&y.any(b));
    }
    u32 needed(Pair y)const{
        return max(y.any(a)?0:a.done,y.any(b)?0:b.done);
    }
    bool all(Pair y,u32 cut)const{
        return (a.done<=cut||y.any(a))&&(b.done<=cut||y.any(b));
    }
};
struct Branch{
    u32 i=0,f=0;
    u64 pc=0;
    Rec root;
    Pair args;
};
struct Score{
    u64 cond=0,miss=0,cost=0;
    void add(const Timed&e){cond++;miss+=e.miss();cost+=e.cost;}
};
int main(int argc,char**argv){
    assert(argc==6);Reader rdr(argv[1],160u<<20);constexpr int N=2400000;
    Rec reg[66];reg[65]={0,0};
    u64 expected=0;u32 tag=0;
    Inst a;Timed e;
    deque<Branch> hist;Pair flags;
    map<string,Score> totals;
    for(u32 i=1;i<=N;i++){
        assert(rdr.next(a));
        if(a.pc!=expected){fill_n(reg,65,Rec{});flags={};hist.clear();}
        expected=a.branch()?a.target:a.pc+4;
        u32 done=0;
        do{assert(fread(&e,sizeof(e),1,stdin)==1&&e.pc==a.pc);done=max(done,e.x());}while(!e.end());
        if(a.type==3){
            bool active=i>400000;
            if(active)totals["base"].add(e);
            while(!hist.empty()&&hist.front().i+256<i)hist.pop_front();
            if(a.nin==1&&(a.src[0]==64||a.src[0]<31)&&reg[a.src[0]].id){
                bool nz=a.src[0]==64;Rec r=reg[a.src[0]];
                auto p=nz?flags:Pair{{0,0},r,true};
                Branch b{i,e.f(),a.pc,r,p};
                if(active&&r.done>=e.f()){
                    bool root=false,rootG=false,same=false,overlap=false,transfer=false;
                    bool cross=false,both=false,earlier=false,separate=false,ordered=false,pcdiff=false;
                    u32 cut=e.f()-1,lead=0,late=0;
                    for(auto&x:hist){
                        if(x.root==r){root=true;rootG=!nz;}
                        if(!p.valid||!x.args.valid||!p.shared(x.args,cut))continue;
                        overlap=true;
                        same|=p.same(x.args);
                        if(!p.same(x.args)){
                            u32 available=max({e.f()+3,p.needed(x.args),x.args.needed(p)});
                            if(available+2<e.x()&&p.shared(x.args,available+1)){
                                lead=max(lead,e.x()-available-2);
                                if(p.a.id&&x.args.a.id)late=max(late,e.x()-available-2);
                            }
                        }
                        if(!p.all(x.args,cut)||!x.args.all(p,cut))continue;
                        transfer=true;
                        bool diff=!p.same(x.args);
                        cross|=diff;
                        both|=diff&&p.a.id&&x.args.a.id;
                        earlier|=x.f<e.f();
                        separate|=x.f+2<=e.f();
                        ordered|=x.f+2<=e.f()&&diff;
                        pcdiff|=x.pc!=a.pc;
                    }
                    auto add=[&](const char* name,bool y){if(y)totals[name].add(e);};
                    add("pending",true);add("repeat",root);add("repeatG",rootG);
                    add("pair",same);add("share",overlap);add("transfer",transfer);
                    add("cross",cross);add("bounds",both);add("early",earlier);
                    add("spaced",separate);add("ordered",ordered);add("otherpc",pcdiff);
                    add("union",root||transfer);
                    add("lead",lead>0);add("late",late>0);add("late10",late>=10);
                    if(e.miss()){
                        totals["lead"].cost-=lead?e.cost-lead:0;
                        totals["late"].cost-=late?e.cost-late:0;
                        totals["late10"].cost-=late>=10?e.cost-late:0;
                    }
                }
                hist.push_back(b);
            }
        }
        Pair pending;
        if(a.type==0&&(a.nin==1||a.nin==2)){
            pending.valid=true;
            for(int j=0;j<a.nin;j++){
                int src=a.src[j];Rec w=reg[src];
                if((src>=31&&src!=65)||w.done==UINT32_MAX)pending.valid=false;
                (j?pending.b:pending.a)=w;
            }
            if(pending.a.id>pending.b.id)swap(pending.a,pending.b);
        }
        for(u32 j=0;j<a.nout;j++)if(a.dst[j]!=65){
            reg[a.dst[j]]={++tag,done};if(a.dst[j]==64)flags=pending;
        }
    }
    assert(!rdr.next(a)&&fgetc(stdin)==EOF&&feof(stdin)&&!ferror(stdin));
    auto&z=totals["base"];
    assert(z.cond==strtoull(argv[3],nullptr,10)&&z.miss==strtoull(argv[4],nullptr,10)&&z.cost==strtoull(argv[5],nullptr,10));
    cout<<"name,key,cond,miss,cost\n";
    for(auto&[k,s]:totals)cout<<argv[2]<<","<<k<<","<<s.cond<<","<<s.miss<<","<<s.cost<<"\n";
}
