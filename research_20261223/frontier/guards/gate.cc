#include "../cut/model.hh"
using namespace cut;
struct Slot {
    U last=0,step=0;
    B l=0,s=0,pend=0;
    void observe(U v){
        assert(pend);--pend;
        if(l){
            U d=v-last;s=step==d?min(255,s+1):1;step=d;
        }
        l=v==last?min(255,l+1):1;last=v;
    }
};
struct Profile{
    struct Feedback{int i;U v;array<Slot*,4> data;};
    deque<Feedback>q;
    array<unordered_map<U,Slot>,4>map;
    int lag,threshold;
    Profile(int t,int n):lag(t),threshold(n){}
    int at(U id,U h,U val,int t){
        while(!q.empty()&&q.front().i+lag<t){
            auto&m=q.front();for(auto*p:m.data)p->observe(m.v);
            q.pop_front();
        }
        U best=0;int rank=0;bool any=false;
        Feedback f{t,val,{}};
        const int lengths[]={0,4,12,24};
        U base=scramble(id);
        for(int k=0;k<4;++k){
            U key=base^(h&((U(1)<<lengths[k])-1));
            auto&s=map[k][key];f.data[k]=&s;
            auto offer=[&](U v,int conf){
                if(v==val&&conf)any=true;
                if(conf>rank){best=v;rank=conf;}
            };
            offer(s.last,s.l);offer(s.last+s.step*(s.pend+1),s.s);
            assert(s.pend<254);++s.pend;
        }
        q.push_back(f);
        return int(any)+2*int(rank>=threshold)+4*int(rank>=threshold&&best==val);
    }
};
struct Symbol{
    U val=0;
    int id=0;
    B vp=0;
    bool known=false;
};
struct Edge{int at,src;unsigned int yes,no;};
enum Control{ANY,VAL,LOAD,ZERO,SMALL,PEER,LIT,BASE,BASEMATCH,BC,BCMATCH,ACT,ACTMATCH,USE,USEMATCH,AUG,AUGMATCH,ALL,IMPLIED,LAST};
const char*names[]={"any","value","load","zero","small","peer","literal","base","base_any","prebranch","prebranch_any","branch","branch_any","use","use_any","base_use","base_use_any","all","implied"};
int main(int argc,char**argv){
    if(argc==1){cout<<"name,n,mode,edges,wrong,uses,savedEdges,loadEdges,cycles,saved\n";return 0;}
    assert(argc==5);int n=atoi(argv[4]),warm=n/3;
    int lag=getenv("LAG")?atoi(getenv("LAG")):32,threshold=getenv("THRESH")?atoi(getenv("THRESH")):32;
    bool x86=atoi(argv[3])!=0;
    Graph g(n,getenv("ROB")?atoi(getenv("ROB")):384,6,10,2);
    g.read(argv[1],x86,bool(getenv("FLAT")));
    vector<Symbol>syms(n+1);
    vector<unsigned>grant(n+1),bad(n+1);
    vector<Edge>edges;
    unique_ptr<Source>arm;
    unique_ptr<v2::Stream>intel;
    if(x86)intel=make_unique<v2::Stream>(argv[1]);else arm=make_unique<Source>(argv[1]);
    Profile producer(lag,threshold),pre(lag,threshold),post(lag,threshold),direct(lag,threshold);
    U history=0;
    int j=0;
    for(int i=1;i<=n;++i){
        auto&r=g.recs[i];
        auto&s=syms[i];
        U next=history;
        if(x86){
            const auto&v=intel->next();assert(r.pc==v.pc());
            int w=v.size(0);
            s.known=!v.bytes[8]&&v.address(0)&&!v.address(1)&&!v.address(4)&&!v.address(5)
                &&(w==1||w==2||w==4||w==8)&&!v.bytes[119]
                &&v.bytes[10]&&v.bytes[10]!=25&&v.bytes[10]!=26&&!v.bytes[11];
            if(s.known){s.val=v.data(0);s.id=v.bytes[10];}
            if(v.bytes[8])next=(history<<4)^(scramble(r.pc)&14)^v.bytes[9];
        }else{
            Rec a;if(!arm->read(a))throw runtime_error("short record");assert(r.pc==a.pc);
            s.known=(a.scalarload()||(a.alu()&&a.nout==1&&a.out[0]<31));
            if(s.known){s.val=a.v[0].lo;s.id=1+a.out[0];}
            if(a.br())next=(history<<4)^(scramble(r.pc)&14)^a.taken;
        }
        if(s.known)s.vp=producer.at(r.pc,history,s.val,i);
        for(int k=0;k<r.parents;++k){
            int p=r.producer[k];
            auto&a=syms[p];auto&rr=g.recs[p];
            if(!grant[p])continue;
            unsigned yes=grant[p],no=bad[p];
            if(a.known){
                auto code=direct.at(scramble(r.pc)^rr.pc,history,a.val,i);
                if(code&1)yes|=1<<USEMATCH;
                if(code&4)yes|=1<<USE;
                else if(code&2)no|=1<<USE;
                if(yes&((1<<BASEMATCH)|(1<<USEMATCH)))yes|=1<<AUGMATCH;
                if(yes&((1<<BASE)|(1<<USE)|(1<<ACT)))yes|=1<<AUG;
                if(no&((1<<BASE)|(1<<USE)|(1<<ACT)))no|=1<<AUG;
            }
            if(i>warm)edges.push_back({i,k,yes,no});
        }
        if(j<int(g.events.size())&&g.events[j].i==i){
            auto&e=g.events[j++];
            if(!e.miss){
                vector<int>operands;
                for(int k=0;k<r.parents;++k){
                    int p=r.producer[k];auto&z=g.recs[p];operands.push_back(p);
                    if(z.lat<4)for(int m=0;m<z.parents;++m)operands.push_back(z.producer[m]);
                }
                sort(operands.begin(),operands.end());operands.erase(unique(operands.begin(),operands.end()),operands.end());
                for(int p:operands){
                    if(p<=i-g.rob)continue;
                    auto&a=syms[p];auto&z=g.recs[p];
                    unsigned y=(1<<ANY),b=0;
                    if(a.known){
                        y|=1<<VAL;
                        if(z.lat>=4)y|=1<<LOAD;
                        if(a.val==0)y|=1<<ZERO;
                        if(a.val<4096||a.val>=U(-4095))y|=1<<SMALL;
                        for(int other:operands)if(other!=p&&syms[other].known&&syms[other].val==a.val)y|=1<<PEER;
                        if(y&((1<<PEER)|(1<<SMALL)))y|=1<<LIT;
                        U key=scramble(r.pc)^z.pc;
                        auto offer=[&](int code,int index){
                            if(code&1)y|=1<<(index+1);
                            if(code&4)y|=1<<index;
                            else if(code&2)b|=1<<index;
                        };
                        offer(a.vp,BASE);offer(pre.at(key,history,a.val,i),BC);
                        offer(post.at(key^((next&1)<<63),next,a.val,i),ACT);
                        if(y&((1<<LIT)|(1<<BASEMATCH)|(1<<ACTMATCH)))y|=1<<ALL;
                        if(y&((1<<LIT)|(1<<BASE)))y|=1<<IMPLIED;
                    }
                    grant[p]|=y;bad[p]|=b;
                }
            }
        }
        history=next;
    }
    vector<Time>t=g.times;
    for(int mode=0;mode<LAST;++mode){
        int use=0,w=0,num=0,advanced=0,loads=0;
        auto pos=edges.begin();
        for(int i=warm+1;i<=n;++i){
            if(pos==edges.end()||pos->at>i){t[i]=g.step(i,t);continue;}
            auto&r=g.recs[i];Record saved=r;int keep=0;bool adj=false;
            for(int k=0;k<saved.parents;++k){
                if(pos!=edges.end()&&pos->at==i&&pos->src==k){
                    auto&e=*pos++;++num;
                    if(e.no>>mode&1)++w;
                    if(e.yes>>mode&1){++use;adj=true;continue;}
                }
                r.producer[keep++]=saved.producer[k];
            }
            r.parents=keep;
            t[i]=g.step(i,t);r=saved;
            if(adj&&t[i].done<g.step(i,t).done){advanced++;loads+=r.lat>=4;}
        }
        assert(pos==edges.end());
        cout<<argv[2]<<','<<n-warm<<','<<names[mode]<<','<<num<<','<<w<<','<<use<<','<<advanced<<','<<loads<<','<<g.times[n].ret-g.times[warm].ret<<','<<g.times[n].ret-t[n].ret<<'\n';
    }
}
