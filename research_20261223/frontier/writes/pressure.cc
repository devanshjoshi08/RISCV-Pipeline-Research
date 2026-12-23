#include "../cut/model.hh"
#include "dyad.hh"
#include "chronological.hh"
#include <queue>
using namespace cut;
struct Store{
    int i=0,source=0,fromStore=0,lat=0,group=0;
    U line=0,addr=0;
    int bytes=0;
    bool partial=false,need=false;
};
struct Seen{
    int owner=0;
    U written=0;
};
struct Meta{int start=0,end=0,store=0;bool skip=false;};
struct Bytes{
    unordered_map<U,array<int,8>>last;
    vector<int>in;
    int read(U a,int n){
        int prior=-1,old=INT_MAX;
        for(int j=0;j<n;){
            int b=(a+j)%8;
            auto it=last.find((a+j)/8);
            if(it==last.end()){old=0;j+=8-b;continue;}
            for(int k=b;k<8&&j<n;++k,++j){
                int p=it->second[k];
                if(p&&p!=prior)in.push_back(p);
                prior=p;old=min(old,p);
            }
        }
        return old;
    }
    void store(U a,int n){
        for(int j=0;j<n;){
            int b=(a+j)%8;
            auto&v=last[(a+j)/8];
            for(int k=b;k<8&&j<n;++k,++j)v[k]=current;
        }
    }
    int current=0;
};
struct Panel{
    Graph&g;int n,warm;
    vector<Meta>info;
    vector<Store>stores{Store{}};
    vector<int>groupEnd{0};
    vector<int>edges;
    vector<Time>t;
    int missing=0,distant=0,need=0,part=0,count=0,rmw=0;
    Panel(Graph&g_,int warm_):g(g_),n(g.n),warm(warm_),info(n+1),t(n+1){}
    void ingest(const char*path){
        ModelMemory memory;
        v2::Stream f(path);Bytes prior;unordered_map<U,Seen>seen;
        for(int i=1;i<=n;++i){
            auto&z=f.next();auto&r=g.recs[i];auto&x=info[i];
            U a=z.address(0),b=z.address(4);int w=z.size(0),s=z.size(4);
            assert(!z.address(1)&&!z.address(5)&&r.pc==z.pc());
            if(a){
                Record m;memory.access(m,i,a,false);
                assert(m.lat==r.lat&&m.fill==r.fill&&m.fillDelay==r.fillDelay);
                x.start=prior.in.size();int earliest=prior.read(a,w);x.end=prior.in.size();
                x.skip=r.fillDelay&&earliest>=r.fill&&(a&63)+w<=64;
                if(m.lat>4)seen.erase(a>>6);
                if(auto it=seen.find(a>>6);it!=seen.end()&&it->second.owner&&!x.skip)stores[it->second.owner].need=true;
            }
            if(!b)continue;
            prior.current=i;prior.store(b,s);
            U line=b>>6;Store y;y.i=i;y.line=line;y.addr=b;y.bytes=s;
            x.store=stores.size();
            auto*p=memory.l1.get(line);
            if(p){y.source=p->source;y.fromStore=p->delay!=0;}
            else y.source=-1;
            if(!a||(a>>6)!=line){
                Record m;y.lat=memory.touch(line,i,2,m,bool(a));
                if(y.lat>4){
                    y.source=m.rfoSource;y.fromStore=m.rfoDelay!=0;
                    assert(m.rfoSource==r.rfoSource&&m.rfoDelay==r.rfoDelay);
                    seen[line]={x.store,0};
                }
            }else{assert(y.source);y.lat=4;rmw+=i>warm;}
            auto&v=seen[line];
            if(v.owner){
                int len=min(s,64-int(b&63));U mask=(~U(0)>>(64-len))<<(b&63);
                v.written|=mask;
                if(v.owner==x.store)y.partial=v.written!=~U(0);
                else stores[v.owner].partial=v.written!=~U(0);
            }
            assert(y.source>=0&&y.source<=i);
            if(stores.size()==1||stores.back().line!=y.line)groupEnd.push_back(x.store);
            y.group=int(groupEnd.size())-1;groupEnd.back()=x.store;
            stores.push_back(y);
        }
        edges.swap(prior.in);
        for(auto&y:stores)if(y.i>warm){
            count++;if(y.lat>4){missing++;distant+=y.lat==170;need+=y.need;part+=!y.need&&y.partial;}
        }
    }
    void eval(string name,int cap,int port,bool post,string mode,int slots=0,bool merged=false,int speculative=0,int shift=0,int depth=0,int retry=0){
        vector<int>resp(stores.size()),release(stores.size());
        bool timeline=(getenv("TIMELINE")||depth)&&mode!="full";
        int latency=getenv("MERGE_LAT")?atoi(getenv("MERGE_LAT")):2;
        dyad::Chronological co(release,cap,latency,cap*3/2,timeline?mode:"",depth,retry);
        vector<int>credit(slots);
        long outstanding=0,spilled=0,req_wait=0;
        int combined=0;
        bool coded=mode=="dyad"||mode=="greedy"||mode=="parity"||mode=="half"||mode=="late"||mode=="committed"||mode=="codec"||mode=="nomerge";
        bool paired=coded||mode=="pair"||mode=="simple"||mode=="freepair";
        bool flexible=mode=="flex"||paired,oracle=mode=="pack";
        int packed=-1,attempts=0;
        vector<B>reserved(paired?2*n:0);
        // At retirement of a matching younger store, the older slot can be
        // released even if its line has not drained. The younger slot carries
        // the combined value until both would have drained in the base model.
        multiset<int>tokens;
        vector<int>last{0};
        auto same=[&](int q){
            if(q<2||!shift)return false;
            auto&a=stores[q];auto&b=stores[q-1];U tag=a.addr>>shift;
            return tag==(b.addr>>shift)&&tag==((a.addr+a.bytes-1)>>shift)&&tag==((b.addr+b.bytes-1)>>shift);
        };
        int pos=0,blocked=0,deep=0,peak=0,wait=0,queue=0;
        bool immediate=mode=="zero",early=mode=="rename",late=mode=="retire";
        bool perfect=mode=="perfect",reduced=mode=="l2",partial=mode=="dead",older=mode=="old";
        int prev=0;
        for(int i=1;i<=n;++i){
            auto&r=g.recs[i];auto&x=info[i];int q=x.store;
            int ren=max(t[i-1].ren,i>g.width?t[i-g.width].ren+1:0);
            if(i>g.rob)ren=max(ren,t[i-g.rob].ret+1);
            if(g.recs[i-1].miss)ren=max(ren,t[i-1].done+g.redirect);
            int floor=q>cap&&cap?release[q-cap]+1:0;
            if(q&&timeline)floor=co.barrier(q,ren);
            if(q&&merged){
                int oldest=stores[q].group-cap;
                floor=oldest>0?release[groupEnd[oldest]]+1:0;
            }
            if(q&&flexible){
                floor=0;
                if(int(tokens.size())>=cap){floor=*tokens.begin()+1;tokens.erase(tokens.begin());}
                if(paired&&q>cap*3/2)floor=max(floor,release[q-cap*3/2]+1);
            }
            if(q&&(oracle||(post&&shift))){
                if(!same(q))last.push_back(q);else{combined+=i>warm;last.back()=q;}
                int oldest=int(last.size())-1-cap;
                floor=oldest>0?release[last[oldest]]+1:0;
            }
            if(q>speculative&&speculative){
                int next=t[stores[q-speculative].i].ret+1;
                if(next>ren){if(i>warm){blocked++;wait+=next-ren;}ren=next;}
            }
            if(!post&&floor>ren){if(i>warm){blocked++;wait+=floor-ren;}ren=floor;}
            int issue=ren+2;
            for(int j=0;j<r.parents;++j)issue=max(issue,t[r.producer[j]].done);
            int done=issue+r.lat;
            if(r.lat>=4){
                for(int j=x.start;j<x.end;++j)done=max(done,t[edges[j]].done+1);
                if(r.fill&&!x.skip){
                    int finish=r.fillDelay?resp[info[r.fill].store]:t[r.fill].done;
                    done=max(done,finish);
                }
            }
            int ret=max(done,max(t[i-1].ret,i>g.width?t[i-g.width].ret+1:0));
            if(post&&floor>ret){if(i>warm){blocked++;wait+=floor-ret;}ret=floor;}
            t[i]={ren,done,ret};
            if(!q)continue;
            auto&y=stores[q];int predecessor=y.fromStore?resp[info[y.source].store]:t[y.source].done;
            int ready=predecessor;
            if(y.lat>4){
                int start=early?ren:late?ret:done-int(r.lat==1);
                int latency=reduced?min(13,y.lat):y.lat;
                if(mode=="mask"&&!y.need)latency=min(42,y.lat);
                bool skip=immediate||(partial&&!y.need)||(older&&!y.need&&!y.partial);
                auto slot=min_element(credit.begin(),credit.end());
                if(slots&&!skip&&start<*slot){
                    if(i>warm){spilled++;req_wait+=*slot-start;}
                    start=*slot;
                }
                ready=skip?0:max(predecessor,start+latency);
                if(slots&&!skip)*slot=ready;
                if(i>warm&&!skip)outstanding+=ready-start;
            }
            resp[q]=ready;
            int slot=port&&q>port?release[q-port]+1:0;
            int drain=max(max(ret,slot),prev);
            if(i>warm&&ready>drain){deep++;queue+=ready-drain;}
            if(!perfect)drain=max(drain,ready);
            if(timeline){
                auto&old=stores[q-1];
                bool simple=g.recs[old.i].lat==1&&r.lat==1;
                co.add(q,old,y,shift,t[old.i].done,done,ret,drain,simple,i>warm);
            }
            if(flexible){
                int merge=ret;
                bool tryMerge=same(q)&&packed!=q-1;
                if(paired&&tryMerge){
                    auto&a=stores[q-1];
                    bool disjoint=a.addr+a.bytes<=y.addr||y.addr+y.bytes<=a.addr;
                    bool simple=g.recs[a.i].lat==1&&r.lat==1;
                    tryMerge=disjoint&&(mode!="simple"||simple);
                    merge=max(t[a.i].done,done)+(mode=="freepair"?0:2);
                    if(coded){
                        int width=1<<shift;
                        int off1=a.addr&(width-1),off2=y.addr&(width-1);
                        bool natural=dyad::natural(a.addr,a.bytes)&&dyad::natural(y.addr,y.bytes);
                        bool exact=dyad::accepts(dyad::span(off1,a.bytes),dyad::span(off2,y.bytes));
                        if(disjoint&&natural)assert(exact);
                        tryMerge=tryMerge&&simple&&exact&&(natural||mode=="codec")&&mode!="nomerge";
                        if(mode=="half")tryMerge&=(off1<width/2)!=(off2<width/2);
                        if(mode=="parity")tryMerge&=!(q&1);
                        else if(mode=="greedy")tryMerge&=t[a.i].done<done;
                        else if(mode=="committed")merge=ret+2;
                        if(mode=="late")merge+=4;
                    }
                    if(tryMerge){
                        attempts+=i>warm;
                        if(merge>=int(reserved.size()))reserved.resize(merge+128);
                        if(reserved[merge]&&mode!="freepair")tryMerge=false;
                        reserved[merge]=1;
                    }
                }
                if(tryMerge&&prev>=merge){
                    auto it=tokens.find(prev);assert(it!=tokens.end());
                    tokens.erase(it);tokens.insert(merge);combined+=i>warm;
                    if(paired)packed=q;
                }
                // Reserve the decision even if the older store drains during transfer.
                if(coded&&tryMerge)packed=q;
                tokens.insert(drain);
            }
            release[q]=prev=drain;
            int arrival=post?ret:ren;
            while(pos<q&&release[pos]<arrival)++pos;
            if(i>warm)peak=max(peak,q-pos+1);
        }
        cout<<name<<','<<n-warm<<','<<cap<<','<<port<<','<<post<<','<<mode<<','<<count<<','<<rmw<<','<<missing<<','<<distant<<','<<need<<','<<part<<','<<blocked<<','<<wait<<','<<deep<<','<<queue<<','<<peak<<','<<g.times[n].ret-g.times[warm].ret<<','<<t[n].ret-t[warm].ret;
        if(getenv("TRAFFIC"))cout<<','<<slots<<','<<merged<<','<<outstanding<<','<<spilled<<','<<req_wait;
        if(getenv("SPLIT"))cout<<','<<speculative<<','<<shift<<','<<combined;
        if(getenv("PAIR")||getenv("DYAD"))cout<<','<<shift<<','<<combined<<','<<attempts;
        if(getenv("TIMELINE")||getenv("PACK")){
            co.finish();
            cout<<','<<shift<<','<<latency<<','<<slots<<','<<co.paired<<','<<co.advanced<<','<<co.collision<<','<<co.attempt;
        }
        if(getenv("PACK"))cout<<','<<depth<<','<<retry<<','<<co.appended;
        cout<<'\n';
    }
};
int main(int argc,char**argv){
    if(argc==1){
        cout<<"name,n,entries,ports,post,mode,stores,rmw,miss,deep,need,part,blocked,wait,holds,queue,peak,original,cycles";
        if(getenv("TRAFFIC"))cout<<",slots,combined,outstanding,spilled,req_wait";
        if(getenv("SPLIT"))cout<<",sq,shift,merges";
        if(getenv("PAIR")||getenv("DYAD"))cout<<",shift,merges,attempts";
        if(getenv("TIMELINE")||getenv("PACK"))cout<<",shift,lag,slots,paired,advanced,rejected,attempts";
        if(getenv("PACK"))cout<<",depth,retry,appended";
        cout<<'\n';return 0;
    }
    assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
    setenv("SP_ENGINE","1",1);setenv("WA_CACHE","2",1);
    Graph g(n,384,6,10,2);g.read(argv[1],true,false);
    Panel a(g,warm);a.ingest(argv[1]);
    if(getenv("PACK")){
        int slots=getenv("MSHRS")?atoi(getenv("MSHRS")):0;
        for(int cap:{64,68,72,80,96})a.eval(argv[2],cap,2,false,"full",slots);
        for(int shift:{4,5}){
            for(int depth:{2,3,4})for(int retry:{0,4})a.eval(argv[2],64,2,false,"join",slots,false,0,shift,depth,retry);
            for(auto mode:{"equal8","ordered","fresh","post"})a.eval(argv[2],64,2,false,mode,slots,false,0,shift,4,4);
        }
        return 0;
    }
    if(getenv("TIMELINE")){
        int slots=getenv("MSHRS")?atoi(getenv("MSHRS")):0;
        for(int cap:{48,64,68,72,80,96})a.eval(argv[2],cap,2,false,"full",slots);
        a.eval(argv[2],64,2,false,"check",slots,false,0,4);
        for(int shift:{4,5}){
            for(auto mode:{"join","opposite","even","single","equal8","post"})a.eval(argv[2],64,2,false,mode,slots,false,0,shift);
            for(int cap:{48,96})a.eval(argv[2],cap,2,false,"join",slots,false,0,shift);
        }
        return 0;
    }
    if(getenv("DYAD")){
        for(int cap:{48,64,68,72,80,96})a.eval(argv[2],cap,2,false,"full");
        a.eval(argv[2],64,2,false,"nomerge",0,false,0,4);
        for(int shift:{4,5}){
            for(auto mode:{"dyad","greedy","parity","half","late","committed","codec"})a.eval(argv[2],64,2,false,mode,0,false,0,shift);
        }
        return 0;
    }
    if(getenv("PAIR")){
        for(int cap:{48,64,68,72,80,96})a.eval(argv[2],cap,2,false,"full");
        for(int shift:{4,5,6}){
            for(int cap:{48,64,96})a.eval(argv[2],cap,2,false,"pair",0,false,0,shift);
            for(auto mode:{"simple","freepair"})a.eval(argv[2],64,2,false,mode,0,false,0,shift);
        }
        return 0;
    }
    if(getenv("SPLIT")){
        a.eval(argv[2],64,2,false,"full");
        a.eval(argv[2],80,2,false,"full");
        a.eval(argv[2],96,2,false,"full");
        for(int shift:{3,4,5,6}){
            a.eval(argv[2],64,2,false,"flex",0,false,0,shift);
            a.eval(argv[2],64,2,false,"pack",0,false,0,shift);
        }
        for(auto [spec,post]:vector<pair<int,int>>{{48,16},{56,8},{64,16},{64,32}}){
            for(int shift:{0,4,6})a.eval(argv[2],post,2,true,"full",0,false,spec,shift);
        }
        return 0;
    }
    if(getenv("TRAFFIC")){
        for(int slots:{0,8,16}){
            for(bool merged:{false,true}){
                for(auto mode:{"full","mask","dead","old"})a.eval(argv[2],64,2,false,mode,slots,merged);
            }
            for(auto mode:{"full","mask","dead"})a.eval(argv[2],32,2,true,mode,slots,true);
        }
        return 0;
    }
    a.eval(argv[2],0,0,false,"full");
    for(auto [cap,post]:vector<pair<int,bool>>{{64,false},{96,false},{32,true},{64,true}}){
        for(auto mode:{"full","perfect","zero","rename","retire","l2","dead","old"})a.eval(argv[2],cap,2,post,mode);
        a.eval(argv[2],cap,0,post,"full");
    }
}
