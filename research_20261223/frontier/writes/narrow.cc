#define main original_pressure_main
#include "pressure.cc"
#undef main
struct Intervening{
    vector<pair<U,int>>data;
    vector<int>control,conditional,reads;
    Intervening(const char*path,int n):data(n+1),control(n+1),conditional(n+1),reads(n+1){
        v2::Stream stream(path);
        for(int i=1;i<=n;++i){
            auto&x=stream.next();data[i]={x.address(0),x.size(0)};
            control[i]=control[i-1]+int(x.bytes[8]!=0);
            conditional[i]=conditional[i-1]+(x.bytes[8]&&x.bytes[120]==2);
            reads[i]=reads[i-1]+int(x.address(0)!=0);
        }
    }
};
void run(const char*name,Panel&p,const Intervening&iv,int cap,int shift,int depth,string mode,bool split){
    auto&g=p.g;auto&t=p.t;const auto&s=p.stores;
    int slots=getenv("MSHRS")?atoi(getenv("MSHRS")):16;
    int ports=getenv("PORTS")?atoi(getenv("PORTS")):2;
    int delay=getenv("MERGE_LAT")?atoi(getenv("MERGE_LAT")):4;
    int retry=getenv("RETRY")?atoi(getenv("RETRY")):4;
    int width=1<<shift;
    vector<int>resp(s.size()),release(s.size());
    vector<int>credit(slots),drains{0};
    int active=0,hit=0,hazard=0,pre=0,wide=0,ev=0,arrive=0,branches=0;
    vector<B>risk(p.n+1);
    dyad::Chronological co(release,cap,delay,max(cap,96),depth?mode:"check",depth,retry);
    auto service=[&]{
        auto [stamp,b]=co.jobs.top();
        int prev=co.paired;
        co.execute();
        if(co.paired==prev)return;
        auto&fr=co.parts[b];
        int first=s[fr.lo].i,last=s[fr.hi].i;
        pre+=stamp<t[last].ret;
        branches+=iv.control[last-1]>iv.control[first];
        int ready=stamp+delay;
        if(ready>=release[fr.hi])return;
        ++ev;
        if(iv.reads[last-1]==iv.reads[first])return;
        for(int i=first+1;i<last;++i){
            auto[a,w]=iv.data[i];if(!a)continue;
            auto&r=g.recs[i];
            int issue=t[i].ren+2;
            for(int j=0;j<r.parents;++j)issue=max(issue,t[r.producer[j]].done);
            if(issue<ready||issue>=release[fr.hi])continue;
            if(!risk[i])active++;risk[i]|=1;
            if((a>>shift)>(s[b].addr>>shift)||((a+w-1)>>shift)<(s[b].addr>>shift))continue;
            if(!(risk[i]&2))hit++;risk[i]|=2;
            for(int k=fr.lo;k<=fr.hi;++k)if(i<s[k].i&&s[k].addr<a+w&&s[k].addr+s[k].bytes>a){
                if(!(risk[i]&4))hazard++;risk[i]|=4;
            }
        }
    };
    for(int i=1;i<=p.n;++i){
        auto&r=g.recs[i];auto&x=p.info[i];int q=x.store;
        int ren=max(t[i-1].ren,i>g.width?t[i-g.width].ren+1:0);
        if(i>g.rob)ren=max(ren,t[i-g.rob].ret+1);
        if(g.recs[i-1].miss)ren=max(ren,t[i-1].done+g.redirect);
        int pieces=split?(s[q].bytes+width-1)/width:1;
        if(q){
            if(q>co.age)ren=max(ren,release[q-co.age]+1);
            for(int j=0;j<pieces;++j){
                while(!co.jobs.empty()&&(co.jobs.top().first<=ren||
                     (int(co.tokens.size())+j>=cap&&co.jobs.top().first<=*co.tokens.begin())))service();
                if(int(co.tokens.size())+j>=cap){
                    ren=max(ren,*co.tokens.begin()+1);co.tokens.erase(co.tokens.begin());
                }
            }
            assert(co.seen<=ren);
        }
        int issue=ren+2;
        for(int j=0;j<r.parents;++j)issue=max(issue,t[r.producer[j]].done);
        int done=issue+r.lat;
        if(r.lat>=4){
            for(int j=x.start;j<x.end;++j)done=max(done,t[p.edges[j]].done+1);
            if(r.fill&&!x.skip)done=max(done,r.fillDelay?resp[p.info[r.fill].store]:t[r.fill].done);
        }
        int ret=max(done,max(t[i-1].ret,i>g.width?t[i-g.width].ret+1:0));
        t[i]={ren,done,ret};
        if(!q)continue;
        auto&y=s[q];auto&o=s[q-1];
        int ready=y.fromStore?resp[p.info[y.source].store]:t[y.source].done;
        if(y.lat>4){
            int start=done-int(r.lat==1);
            auto z=min_element(credit.begin(),credit.end());
            if(slots)start=max(start,*z);
            ready=max(ready,start+y.lat);
            if(slots)*z=ready;
        }
        resp[q]=ready;
        if(i>p.warm){wide+=pieces>1;arrive++;}
        for(int j=0;j<pieces;++j){
            int slot=int(drains.size())>ports?drains[drains.size()-ports]+1:0;
            int drain=max(max(ret,ready),max(slot,drains.back()));
            drains.push_back(drain);
        }
        release[q]=drains.back();
        if(depth){
            bool simple=r.lat==1&&g.recs[o.i].lat==1;
            if(mode=="nocontrol")simple&=iv.control[i-1]==iv.control[o.i];
            if(mode=="noload")simple&=iv.reads[i-1]==iv.reads[o.i];
            if(mode=="nobranch")simple&=iv.conditional[i-1]==iv.conditional[o.i];
            co.add(q,o,y,shift,t[o.i].done,done,ret,release[q],simple,i>p.warm);
        }else co.tokens.insert(release[q]);
        for(int j=1;j<pieces;++j)co.tokens.insert(release[q]);
        assert(int(co.tokens.size())<=cap);
    }
    while(!co.jobs.empty())service();
    cout<<name<<','<<p.n-p.warm<<','<<cap<<','<<width<<','<<depth<<','<<mode<<','<<split<<','<<ports<<','<<slots<<','<<delay<<','<<retry<<','<<arrive<<','<<wide<<','<<co.paired<<','<<co.appended<<','<<co.advanced<<','<<pre<<','<<branches<<','<<ev<<','<<active<<','<<hit<<','<<hazard<<','<<t[p.n].ret-t[p.warm].ret<<'\n';
}
int main(int argc,char**argv){
    if(argc==1){
        cout<<"name,n,cap,width,k,mode,split,ports,slots,lag,retry,stores,wide,groups,deeper,advance,precommit,ctrl,live,between,hit,risk,cycles\n";
        return 0;
    }
    assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
    setenv("SP_ENGINE","1",1);setenv("WA_CACHE","2",1);
    int rob=getenv("ROB")?atoi(getenv("ROB")):384;
    int width=getenv("WIDTH")?atoi(getenv("WIDTH")):6;
    Graph g(n,rob,width,10,2);g.read(argv[1],true,false);
    Panel a(g,warm);a.ingest(argv[1]);Intervening iv(argv[1],n);
    if(getenv("EQUAL")){
        for(int cap:{64,72,80,88,96,100})run(argv[2],a,iv,cap,3,0,"full",true);
        for(int cap:{64,67,72,80,96})run(argv[2],a,iv,cap,4,0,"full",true);
        for(auto mode:{"join","opposite","equal8","post"})run(argv[2],a,iv,64,4,2,mode,true);
        run(argv[2],a,iv,64,3,2,"join",true);
        return 0;
    }
    run(argv[2],a,iv,64,5,4,"join",false);
    for(int w:{4,5}){
        for(int cap:{64,68,72,80,96})run(argv[2],a,iv,cap,w,0,"full",true);
        int k=w==4?2:4;
        for(auto mode:{"join","equal8","post","noload","nocontrol","nobranch"})run(argv[2],a,iv,64,w,k,mode,true);
        run(argv[2],a,iv,80,w,k,"join",true);
    }
}
