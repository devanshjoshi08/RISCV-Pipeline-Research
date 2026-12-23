#include "../cut/model.hh"
using namespace cut;
constexpr int L=512,S=32;
struct Slice{
    int cut=0,head=0,n=0,loads=0;
    bool conflict=false,store=false,fillable=false;
    U h=0;
    array<int,S>nodes{};
    bool record(const Graph&g,int i,int anchor,vector<int>&seen){
        if(anchor<=0||i-anchor>L)return false;
        cut=anchor;head=i;
        auto push=[&](auto&self,int x)->bool{
            if(x<=cut||seen[x]==i)return true;
            if(n>=S)return false;
            seen[x]=i;nodes[n++]=x;
            auto&r=g.recs[x];
            for(int k=0;k<r.parents;++k)if(!self(self,r.producer[k]))return false;
            return true;
        };
        if(!push(push,i))return false;
        sort(nodes.begin(),nodes.begin()+n);
        h=0;
        for(int b=0;b<n;++b){
            int q=nodes[b];auto&r=g.recs[q];
            U code=scramble(r.pc);
            for(int k=0;k<r.parents;++k){
                int p=r.producer[k];
                int id=p<=cut?0:1+int(lower_bound(nodes.begin(),nodes.begin()+n,p)-nodes.begin());
                code=rotl(code,6)^U(id+1);
            }
            h=scramble(h^code);
            if(r.lat>=4){
                ++loads;conflict|=r.store>cut;
                g.each_fill(r,[&](int p,int){fillable|=p>cut&&seen[p]!=i;});
            }
        }
        return true;
    }
    int estimate(const Graph&g,const vector<Time>&t,int rate,bool cautious)const{
        int start=t[cut].ren+2;
        int result[S]{};
        for(int b=0;b<n;++b){
            int q=nodes[b];auto&r=g.recs[q];
            int done=start+b/rate+r.lat;
            for(int k=0;k<r.parents;++k){
                int p=r.producer[k];
                int dep=p<=cut?t[p].done:result[lower_bound(nodes.begin(),nodes.begin()+b,p)-nodes.begin()];
                done=max(done,dep+int(r.lat));
            }
            if(r.store)done=max(done,t[r.store].done+1);
            g.each_fill(r,[&](int y,int delay){
                if(y<=cut)done=max(done,t[y].done+delay);
                else{
                    int p=int(lower_bound(nodes.begin(),nodes.begin()+b,y)-nodes.begin());
                    if(p<b&&nodes[p]==y)done=max(done,result[p]+delay);
                    else if(cautious)done=max(done,t[y].done+delay);
                }
            });
            result[b]=done;
        }
        return result[n-1];
    }
};
struct Last{
    int t[13]{};
    U sig[13]{};int training=0,misp=0;
};
enum Mode{REPEAT,SHAPE,LINK,FAST,STRICT,FIT,STABLE,HOT,LAST};
const char*label[]={"repeat","shape","link","fast","strict","fit","stable","hot"};
struct Decision{
    Slice branch;
    int mode=-1;
};
struct Count{int n=0,err=0,olderr=0;long ops=0,loads=0;};
int main(int argc,char**argv){
    if(argc==1){cout<<"name,n,lag,mode,misses,sites,wrong,offered,fast,early,ops,loads,cycles,saved\n";return 0;}
    assert(argc==5);int n=atoi(argv[4]),warm=n/3;bool x86=atoi(argv[3])!=0;
    Graph g(n,getenv("ROB")?atoi(getenv("ROB")):384,6,10,2);
    g.read(argv[1],x86,bool(getenv("FLAT")));
    for(int lag:{1,2,4}){
        vector<int>seen(n+1);unordered_map<U,Last>hist;
        vector<Decision>hits;
        Count stats[LAST];int misses=0;
        for(auto&e:g.events){
            int i=e.i;auto&h=hist[e.pc];int cut=h.t[lag-1];Slice s;
            int mode=-1;bool newshape=false,offer=false;
            bool repeated=cut&&i-cut<=L;
            if(repeated)mode=REPEAT;
            if(s.record(g,i,cut,seen)){
                mode=SHAPE;newshape=true;
                bool match=h.sig[lag-1]&&h.sig[lag-1]==s.h;
                bool hot=h.misp>=4&&h.misp*64>=h.training;
                bool stable=h.sig[lag-1]&&h.sig[lag-1]==h.sig[2*lag-1]&&h.sig[lag-1]==h.sig[3*lag-1];
                offer=stable&&hot;
                if(match)mode=LINK;
                if(match&&!s.conflict){
                    mode=FAST;
                    if(!s.fillable){
                        mode=STRICT;
                        if(s.n<=16&&s.loads<=4){
                            mode=FIT;
                            if(stable)mode=STABLE;
                            if(offer)mode=HOT;
                        }
                    }
                }
            }
            if(i<=warm){h.training++;h.misp+=e.miss;}
            if(i>warm&&i<n){
                if(e.miss){misses++;hits.push_back({s,mode});hits.back().branch.head=i;}
                for(int m=0;m<=mode;++m){
                    auto&y=stats[m];y.n++;y.err+=e.miss;y.ops+=s.n;y.loads+=s.loads;
                }
                stats[HOT].olderr+=offer&&mode<HOT;
            }
            for(int j=3*lag;j>0;--j){h.sig[j]=h.sig[j-1];h.t[j]=h.t[j-1];}
            h.t[0]=i;h.sig[0]=newshape?s.h:0;
        }
        vector<Time>t=g.times;
        for(int mode=0;mode<LAST;++mode){
            int early=0,fast=0;
            auto it=hits.begin();
            for(int i=warm+1;i<=n;++i){
                if(it==hits.end()||it->branch.head!=i-1){t[i]=g.step(i,t);continue;}
                auto&d=*it++;
                if(d.mode<mode){t[i]=g.step(i,t);continue;}
                if(mode<=LINK){t[i]=g.step(i,t,0);continue;}
                int ready=d.branch.estimate(g,t,2,mode>=STRICT);
                fast+=ready+g.redirect<=t[i-1].ren;
                early+=ready<t[i-1].done;
                int old=t[i-1].done;
                t[i-1].done=min(old,ready);
                t[i]=g.step(i,t);
                t[i-1].done=old;
            }
            assert(it==hits.end());
            auto&y=stats[mode];
            cout<<argv[2]<<','<<n-warm<<','<<lag<<','<<label[mode]<<','<<misses<<','<<y.n<<','<<y.olderr<<','<<y.err<<','<<fast<<','<<early<<','<<y.ops<<','<<y.loads<<','<<g.times[n].ret-g.times[warm].ret<<','<<g.times[n].ret-t[n].ret<<'\n';
        }
    }
}
