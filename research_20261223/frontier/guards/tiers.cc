#include "../cut/model.hh"
using namespace cut;
struct Stats{int enabled=0,inputs=0,moved=0,loads=0,used=0,branches=0;};
int main(int argc,char**argv){
    if(argc==1){cout<<"name,n,depth,branches,enabled,inputs,moved,loads,used,cycles,saved\n";return 0;}
    assert(argc==5);int n=atoi(argv[4]),warm=n/3;
    Graph g(n,getenv("ROB")?atoi(getenv("ROB")):384,6,10,2);
    g.read(argv[1],atoi(argv[3])!=0,bool(getenv("FLAT")));
    vector<Time>t=g.times;
    for(int depth:{1,2,3,6,16,-1,-2,-3}){
        vector<B>mark(n+1),used(n+1);
        Stats s;size_t j=0;
        while(j<g.events.size()&&g.events[j].i<=warm)++j;
        auto enable=[&](auto&self,int p,int d,int minindex)->void{
            if(!d||p<=minindex||mark[p]>=d)return;
            s.enabled+=!mark[p];mark[p]=d;
            auto&r=g.recs[p];
            if(r.lat>=4)return;
            for(int k=0;k<r.parents;++k)self(self,r.producer[k],d-1,minindex);
        };
        for(int i=warm+1;i<=n;++i){
            auto&r=g.recs[i];Record old=r;
            if(depth>0){
                int kept=0;
                for(int k=0;k<old.parents;++k){
                    int p=old.producer[k];
                    if(mark[p]){
                        ++s.inputs;
                        if(!used[p]){++s.used;used[p]=1;}
                    }else r.producer[kept++]=p;
                }
                r.parents=kept;
            }else if((depth==-1&&r.lat==1)||(depth==-2&&r.lat<4)||(depth==-3&&r.lat>=4)){
                s.enabled++;r.lat=0;
            }
            t[i]=g.step(i,t);r=old;
            int latest=t[i].done;
            if(depth>0&&j<g.events.size()&&g.events[j].i==i){
                const auto&e=g.events[j++];
                if(!e.miss){
                    ++s.branches;
                    for(int k=0;k<r.parents;++k)enable(enable,r.producer[k],depth,max(0,i-g.rob));
                }
            }
            auto real=g.step(i,t);assert(real.done>=latest);
            if(real.done>latest){s.moved++;s.loads+=r.lat>=4;}
        }
        int delta=g.times[n].ret-t[n].ret;
        assert(delta>=0);
        cout<<argv[2]<<','<<n-warm<<','<<depth<<','<<s.branches<<','<<s.enabled<<','<<s.inputs<<','<<s.moved<<','<<s.loads<<','<<s.used<<','<<g.times[n].ret-g.times[warm].ret<<','<<delta<<'\n';
    }
}
