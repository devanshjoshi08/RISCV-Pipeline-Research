// PRF-constrained timing screen. No wrong-path execution, no performance claims.
// Replays a correct path, resolves producer/consumer lifetimes, delays allocators
// on unavailable rename tags and consumer scheduling slots. Critical-path proxy.
#include "trace.hh"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <deque>
#include <iostream>
#include <map>
#include <queue>
#include <vector>
#include <unordered_map>
#include <stdexcept>
using namespace std;
struct CacheLine { U id=~0ULL; int age=0,fill=0; };
struct CacheSet {
    CacheLine l[8]{};
    CacheLine* find(U id){for(auto&x:l)if(x.id==id)return &x;return nullptr;}
    void put(U id,int age,int fill){auto*x=l;for(auto&t:l)if(t.age<x->age)x=&t;*x={id,age,fill};}
};
struct Cache {
    vector<CacheSet> sets;
    explicit Cache(int n):sets(n){}
    CacheSet& set(U id){return sets[id%sets.size()];}
    CacheLine* find(U id){return set(id).find(id);}
    void put(U id,int now,int fill){set(id).put(id,now,fill);}
};
constexpr int MAXR=12;
struct MemOp { int lat=4,wait=0,store=0; };
struct Inst{
    B kind,nin,nout;
    bool gap=false,cut=false,miss=false;
    B in[MAXR],out[MAXR];
    U val[MAXR];
    MemOp mem[2]{};int lines=0;
    bool branch()const{return (kind>=3&&kind<=5)||kind>=9;}
};
struct Program{
    vector<Inst> ins;
    explicit Program(const char* path,int n):ins(n+1){
        Cache l1(64),l2(1024),l3(16384);
        array<B,16384> pred;pred.fill(1);U hist=0;
        unordered_map<U,int> stores;
        Source f(path);Rec r;U next=0;
        for(int i=1;i<=n;++i){
            if(!f.read(r))throw runtime_error("insufficient records");
            auto&x=ins[i];
            x.gap=next&&next!=r.pc;next=r.target;
            x.kind=r.kind;x.nin=r.nin;x.nout=r.nout;
            assert(x.nin<=MAXR&&x.nout<=MAXR);
            memcpy(x.in,r.in,x.nin);memcpy(x.out,r.out,x.nout);
            for(int j=0;j<x.nout;j++)x.val[j]=r.v[j].lo;
            x.cut=x.branch()||x.kind==1||x.kind==2||x.kind==6||x.kind==7;
            if(x.kind==3){
                auto&ct=pred[((r.pc>>2)^hist)&(pred.size()-1)];
                x.miss=(ct>=2)!=bool(r.taken);
                if(r.taken)ct=min<int>(3,ct+1);else ct=max<int>(0,ct-1);
                hist=(hist<<1)|r.taken;
            }
            if(x.kind==1||x.kind==2){
                assert(r.size>0 && r.size<=64);
                U first=r.ea>>6,last=(r.ea+r.size-1)>>6;
                for(U id=first;id<=last;id++){
                    auto&m=x.mem[x.lines++];
                    CacheLine* ptr=l1.find(id);
                    if(!ptr){m.lat=13;ptr=l2.find(id);}
                    if(!ptr){m.lat=42;ptr=l3.find(id);}
                    if(!ptr)m.lat=170;
                    if(ptr){m.wait=ptr->fill;ptr->age=i;}
                    if(m.lat>=170)l3.put(id,i,i);
                    if(m.lat>=42)l2.put(id,i,i);
                    if(m.lat>=13)l1.put(id,i,i);
                    auto p=stores.find(id);
                    if(p!=stores.end())m.store=p->second;
                    if(x.kind==2)stores[id]=i;
                }
            }
        }
    }
};
struct Time{int ren=0,issue=0,done=0,ret=0,fill[2]{};};
struct Reg{int p=0,last=0; U val=0; bool inlined=false;};
struct Ports{B sum=0,branch=0,alu=0,fp=0,slow=0,load=0,store=0;
    bool reserve(const Inst&x){
        if(sum>=8)return false;
        if(x.kind==1){if(load>=3)return false;load++;}
        else if(x.kind==2){if(store>=2)return false;store++;}
        else if(x.kind==6){if(fp>=2)return false;fp++;}
        else if(x.kind==7){if(slow>=1)return false;slow++;}
        else if(x.branch()){if(branch>=2)return false;branch++;}
        else{if(alu>=4)return false;alu++;}
        sum++;return true;
    }
};
enum Config{Standard,Atr,AtRpc,Spec,Direct,Literal,Inline};
struct Policy{
    const char* name;
    Config type;int cap=0,bw=0;bool tap=true;
    int miscost=0;
    bool shadow()const{return type==Direct||type==Literal;}
};
struct Event{
    int when,kind,until; U value; int seq;
    bool operator<(const Event&o)const{
        if(when!=o.when)return when>o.when;
        if(kind!=o.kind)return kind>o.kind;
        return seq>o.seq;
    }
};
struct Free{
    Policy policy;
    priority_queue<Event> q;
    int tags,capacity,shadow=0,port=0,porttime=-1,serial=0;
    long long ok=0,small=0,portlost=0,full=0;
    Free(Policy pol,int cap):policy(pol),tags(cap-32),capacity(cap){}
    void tag(int t){q.push({t,0,0,0,serial++});}
    void event(int t,int until,U v){q.push({t,2,until,v,serial++});}
    void advance(int t){
        while(!q.empty()&&q.top().when<=t){
            Event e=q.top();q.pop();
            if(!e.kind){tags++;assert(tags<=capacity);continue;}
            if(e.kind==1){assert(shadow>0);shadow--;continue;}
            if(porttime!=e.when){porttime=e.when;port=0;}
            if(port>=policy.bw){portlost++;tag(e.until);continue;}
            port++;
            bool lit=policy.type==Literal && e.value<U(256-policy.cap);
            if(lit)small++;
            else if(shadow<policy.cap){
                shadow++;ok++;
                q.push({e.until,1,0,0,serial++});
            }else {full++;tag(e.until);continue;}
            tag(min(e.until,e.when+2));
        }
    }
};
void run(const Program&program,int warm,const string&name,int rob,int width,int capacity,Policy policy,bool gshare,bool limited,int strict){
    int n=int(program.ins.size())-1;
    vector<Time> e(n+1);Reg reg[Regs]{};
    Free free(policy,capacity);
    priority_queue<int,vector<int>,greater<int>> iq;
    vector<Ports> ports(4096);
    int hold=0,lastcut=0,pre=0,laststore=0,lastload=0,mis=0,renm=0;
    U links=0,prfstall=0,iqstall=0;
    int high=0;
    for(int i=1;i<=n;i++){
        auto&x=program.ins[i];auto&y=e[i];
        if(x.gap){hold=max(hold,e[i-1].ret+1);lastcut=i-1;laststore=lastload=hold;}
        int alloc=0;
        for(int j=0;j<x.nout;j++)alloc+=x.out[j]<32;
        int re=max({hold,e[i-1].ren,e[max(0,i-width)].ren+1,e[max(0,i-rob)].ret});
        int r0=re;
        if(limited){
            while(!iq.empty()&&iq.top()<=re)iq.pop();
            if(int(iq.size())>=160)re=iq.top();
            if(i>warm)iqstall+=re-r0;
        }
        int r1=re;free.advance(re);
        while(free.tags<alloc){
            if(free.q.empty())throw runtime_error("PRF deadlock");
            re=free.q.top().when;
            free.advance(re);
        }
        free.tags-=alloc;
        if(i>warm){prfstall+=re-r1;high=max(high,capacity-free.tags);renm+=alloc;}
        y.ren=re;
        int is=re+3;
        for(int j=0;j<x.nin;j++)if(x.in[j]!=65)is=max(is,e[reg[x.in[j]].p].done);
        // Conservative dependency on the latest previous store at cache-line granularity.
        if(x.kind==1)for(int j=0;j<x.lines;j++)is=max(is,e[x.mem[j].store].done);
        if(limited){
            for(;;is++){
                if(is>=int(ports.size()))ports.resize(is+8192);
                if(ports[is].reserve(x))break;
            }
            while(!iq.empty()&&iq.top()<=re)iq.pop();
            iq.push(is+1);assert(iq.size()<=160);
        }
        y.issue=is;
        y.done=is+(x.kind==6?4:x.kind==7?3:1);
        if(x.kind==1||x.kind==2){
            for(int j=0;j<x.lines;j++){
                auto&m=x.mem[j];auto&t=e[m.wait];
                y.fill[j]=max(is+m.lat,max(t.fill[0],t.fill[1]));
                if(x.kind==1)y.done=max(y.done,y.fill[j]);
            }
        }
        y.ret=max({y.done+1,e[i-1].ret,e[max(0,i-width)].ret+1});
        if(gshare&&x.miss){
            hold=max(hold,y.done+12+policy.miscost);
            mis+=i>warm;
        }
        if(x.cut){
            int cert=y.done+1;
            if(x.kind==1){
                cert=strict?y.ret:max({cert,laststore,lastload});
                lastload=max(lastload,is+2);
            }
            if(x.kind==2){laststore=max(laststore,is+2);cert=max(cert,laststore);}
            pre=max(pre,cert);lastcut=i;
        }
        for(int j=0;j<x.nin;j++)if(x.in[j]!=65){
            auto&r=reg[x.in[j]];r.last=max(r.last,is+1);
        }
        for(int j=0;j<x.nout;j++)if(x.out[j]!=65){
            const int a=x.out[j];auto&old=reg[a];
            const bool inlineNow=policy.type==Inline&&a<32&&x.val[j]<256;
            if(a<32&&!old.inlined){
                int p=old.p;assert(!p||p<i);
                int earliest=min(y.ret,max({re+1,old.last,e[p].done+1}));
                int atr=(p&&p>=lastcut)?earliest:y.ret;
                int normal=min(atr,max(earliest,pre));
                if(policy.type==Standard)free.tag(y.ret);
                else if(policy.type==Atr)free.tag(atr);
                else if(policy.type==Spec)free.tag(earliest);
                else if(policy.shadow()&&p&&earliest<normal&&(!policy.tap||max(old.last,e[p].done+1)>re+1)){
                    free.event(earliest,normal,old.val);links++;
                }else free.tag(normal);
            }
            // Optimistic: all stale references to narrow values are updated at writeback.
            if(inlineNow)free.tag(y.done+1);
            old={i,0,x.val[j],inlineNow};
        }
    }
    int begin=e[warm+1].ren,end=e[n].ret;
    free.advance(end+4096);
    int inl=0;for(int j=0;j<32;j++)inl+=reg[j].inlined;
    assert(free.tags==capacity-32+inl&&free.shadow==0&&free.q.empty());
    cout<<name<<','<<rob<<','<<width<<','<<capacity<<','<<gshare<<','<<limited<<','<<strict<<','<<n-warm<<','<<policy.name<<','<<policy.miscost<<','<<end-begin<<','<<prfstall<<','<<iqstall<<','<<renm<<','<<high<<','<<mis<<','<<links<<','<<free.ok<<','<<free.small<<','<<free.portlost<<','<<free.full<<'\n';
}
int main(int argc,char**argv){
    assert(argc>=10);
    int n=atoi(argv[3]),warm=atoi(argv[4]),rob=atoi(argv[5]),width=atoi(argv[6]),gshare=atoi(argv[7]),strict=atoi(argv[8]);
    Program p(argv[1],n);
    for(int k=9;k<argc;k++){
        int cap=atoi(argv[k]);assert(cap>=40);
        vector<Policy> policies={
            {"base",Standard},{"atr",Atr},{"atrpc",AtRpc},{"spec",Spec},{"pri",Inline},
            {"direct32",Direct,32,2,true},{"lit32",Literal,32,2,true},{"direct64",Direct,64,2,true},
            {"lit32p2",Literal,32,2,true,2},{"lit32p4",Literal,32,2,true,4},{"lit32read",Literal,32,2,false},
            {"lit0",Literal,0,2,true}};
        for(auto&opt:policies)run(p,warm,argv[2],rob,width,cap,opt,gshare,true,strict);
    }
}
