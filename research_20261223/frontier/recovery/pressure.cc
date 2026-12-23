#include "refbp.h"
#include <queue>
#include <numeric>
using namespace std;
struct Item{
    int complete=0,root=0;
};
struct Cached{
    u64 tag=~u64(0);
    int recency=0;
    Item ready;
};
struct Level{
    vector<array<Cached,8>>set;
    explicit Level(int kb):set(kb*2){}
    Cached* get(u64 x){
        for(auto&b:set[x%set.size()])if(b.tag==x)return &b;
        return nullptr;
    }
    void put(u64 x,int n,Item v){
        auto&a=set[x%set.size()];Cached*victim=&a[0];
        for(auto&b:a)if(b.recency<victim->recency)victim=&b;
        *victim={x,n,v};
    }
};
struct Memory{
    Level l1{32},l2{512},l3{8192};
    unordered_map<u64,Item>store;
    Item read(u64 x,int n,Item prev){
        int d=4;Cached*b=l1.get(x);
        if(!b){d=13;b=l2.get(x);}
        if(!b){d=42;b=l3.get(x);}
        if(!b)d=170;
        Item ready{prev.complete+d,d>4?n:prev.root};
        if(b){
            b->recency=n;
            if(b->ready.complete>ready.complete)ready=b->ready;
        }
        if(d>42)l3.put(x,n,ready);
        if(d>13)l2.put(x,n,ready);
        if(d>4)l1.put(x,n,ready);
        auto st=store.find(x);
        if(st!=store.end()&&st->second.complete+1>ready.complete)ready={st->second.complete+1,st->second.root};
        return ready;
    }
};
struct Timing{int renamed=0,commit=0;};
struct Flight{int birth=0,ready=0,root=0,confidence=0;};
struct Count{
    long total=0,misp=0,wait4=0,wait8=0,wait16=0,dep=0,missdep=0,older=0;
    long sum=0,z16=0,z32=0,z48=0,same=0,other=0;
    int peak=0;
    array<long,5>post{},postmax{};
    vector<int>occ;
};
struct Recovery{
    int snapshot,width,hidden;
    long fwd=0,bi=0,expf=0,expb=0,lostf=0,lostb=0;
    Recovery(int s,int w,int h):snapshot(s),width(w),hidden(h){}
    void add(int n,int older,int behind,int rob){
        int s=snapshot?rob/snapshot:rob;
        int a=snapshot?min(older,n%s):older;
        int b=snapshot?min(behind,s-(n%s)):behind;
        int x=(a+width-1)/width;
        int y=(min(a,b)+width-1)/width;
        fwd+=x;bi+=y;
        expf+=x>hidden;expb+=y>hidden;
        lostf+=max(0,x-hidden);lostb+=max(0,y-hidden);
    }
};
struct Issue{
    int all=0,mem=0,ctrl=0;
    bool tryat(bool ls,bool branch){
        if(all>=8||(ls&&mem>=3)||(branch&&ctrl>=2))return false;
        all++;mem+=ls;ctrl+=branch;return true;
    }
};
int main(int argc,char**argv){
    assert(argc==7);
    int width=atoi(argv[3]),n=atoi(argv[4]),rob=atoi(argv[5]),w=atoi(argv[6]),warm=n/3;
    int cap=getenv("LIMIT")?atoi(getenv("LIMIT")):0;
    int extra=getenv("PENALTY")?atoi(getenv("PENALTY")):0;
    Input stream(argv[1],width,n);
    Reference pred(64);
    vector<Timing>time(n+1);
    vector<Issue>ports(4096);
    int block=0,base=0;
    Memory cache;
    array<Item,256>ready{};
    vector<Flight>live;
    Count c;
    vector<Recovery>policies;
    for(int bandwidth:{4,8})for(int hidden:{4,8})for(int cap:{0,1,2,4,8,16})policies.emplace_back(cap,bandwidth,hidden);
    priority_queue<int,vector<int>,greater<int>>hold;
    for(int i=1;i<=n;++i){
        auto pos=stream.pos;
        auto a=stream.next();
        int rename=max(block,time[i-1].renamed);
        if(i>rob)rename=max(rename,time[i-rob].commit+1);
        if(i>w)rename=max(rename,time[i-w].renamed+1);
        if(cap&&a.type==COND&&int(live.size())>=cap){
            int earliest=INT_MAX;
            for(auto&b:live)earliest=min(earliest,b.ready);
            rename=max(rename,earliest);
        }
        while(!hold.empty()&&hold.top()<=rename)hold.pop();
        if(int(hold.size())>=int(rob*3/8)){
            rename=hold.top();
            while(!hold.empty()&&hold.top()<=rename)hold.pop();
        }
        auto&r=time[i];r.renamed=rename;
        Item src{rename+2,0};
        auto need=[&](int reg){
            if(width&&(reg==0||reg==26))return;
            if(ready[reg].complete>src.complete)src=ready[reg];
        };
        bool isbranch=a.type!=NONE,conditional=a.type==COND;
        int op=0;u64 staddr=0;
        if(width){
            for(int j=12;j<16;++j)need(stream.bytes[pos+j]);
            memcpy(&staddr,stream.bytes.data()+pos+16,8);
        }else{
            op=stream.bytes[pos+8];
            auto p=pos+9;
            if(op==1||op==2)p+=10+(op==2);
            if(op==2)staddr=a.addr;
            if(isbranch)p+=1+(a.taken?8:0);
            int num=stream.bytes[p++];
            for(int k=0;k<num;++k)need(stream.bytes[p++]);
            assert(a.nout==stream.bytes[p]);
        }
        int issue=src.complete;
        for(;;){
            if(issue>=int(ports.size()))ports.resize(ports.size()*2);
            if(ports[issue].tryat(a.load||staddr,isbranch))break;
            ++issue;
        }
        hold.push(issue+1);src.complete=issue;
        Item done{issue+(op==6||op==7?3:1),src.root};
        if(a.load)done=cache.read(a.addr>>6,i,src);
        if(staddr)cache.store[staddr>>6]=done;
        for(int j=0;j<a.nout;++j)ready[a.dst[j]]=done;
        r.commit=max(done.complete,time[i-1].commit);
        if(i>w)r.commit=max(r.commit,time[i-w].commit+1);
        assert(i<2||time[i-1].commit<=r.commit);
        if(i==warm)base=r.commit;
        if(!isbranch)continue;
        auto g=pred.at(a,i-1);
        bool error=conditional&&g.pred!=a.taken;
        if(error)block=done.complete+10+extra;
        if(!conditional)continue;
        live.erase(remove_if(live.begin(),live.end(),[&](auto&b){return b.ready<=rename;}),live.end());
        live.push_back({rename,done.complete,done.root,g.confidence});
        assert(!cap||int(live.size())<=cap);
        if(i<=warm)continue;
        c.total++;c.misp+=error;
        c.wait4+=done.complete-rename>4;c.wait8+=done.complete-rename>8;c.wait16+=done.complete-rename>16;
        c.dep+=done.root!=0;c.missdep+=error&&done.root;
        int depth=live.size();
        c.occ.push_back(depth);
        c.peak=max(c.peak,depth);c.sum+=depth;
        c.z16+=depth>16;c.z32+=depth>32;c.z48+=depth>48;
        if(depth>16){
            int shared=0;
            for(auto&b:live)shared+=b.root&&b.root==done.root;
            c.same+=shared;c.other+=depth;
        }
        int k=0;
        for(int lag:{0,4,8,16,32}){
            int cnt=0;
            for(auto&b:live)cnt+=b.birth+lag<=rename;
            c.post[k]+=cnt;c.postmax[k]=max(c.postmax[k],long(cnt));k++;
        }
        if(error){
            int start=max(1,i-rob);
            auto first=lower_bound(time.begin()+start,time.begin()+i,done.complete,[](const auto&t,int x){return t.commit<x;});
            int older=i-int(first-time.begin())+1;
            int younger=min(max(0,rob-older),max(0,(done.complete-rename)*w));
            c.older+=older;
            for(auto&p:policies)p.add(i,older,younger,rob);
        }
    }
    sort(c.occ.begin(),c.occ.end());
    auto pct=[&](int p){return c.occ.empty()?0:c.occ[c.occ.size()*p/100];};
    for(auto&p:policies){
        cout<<argv[2]<<','<<rob<<','<<w<<','<<n-warm<<','<<time[n].commit-base<<','<<c.total<<','<<c.misp<<','<<c.wait4<<','<<c.wait8<<','<<c.wait16<<','<<c.dep<<','<<c.missdep<<','<<c.older<<','<<c.sum<<','<<c.peak<<','<<pct(95)<<','<<pct(99)<<','<<c.z16<<','<<c.z32<<','<<c.z48<<','<<c.same<<','<<c.other;
        for(int k=1;k<=4;++k)cout<<','<<c.post[k]<<','<<c.postmax[k];
        cout<<','<<p.snapshot<<','<<p.width<<','<<p.hidden<<','<<p.fwd<<','<<p.bi<<','<<p.expf<<','<<p.expb<<','<<p.lostf<<','<<p.lostb<<'\n';
    }
}
