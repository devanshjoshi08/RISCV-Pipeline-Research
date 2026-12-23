#include "ai.hh"
#include <map>
#include <iomanip>
struct Stats{
    int n=0,repeated=0,periodic=0,matched=0,stable=0,loads=0,stores=0;
    int l0miss=0,l1miss=0,l2miss=0,l3miss=0,high=0,changed=0,same=0,sporadic=0;
    int w32=0,w64=0,w128=0,w256=0,w512=0,recurrent=0,evicted=0,persist=0;
    U last=0,stride=0,lastpc=0;
    int prior=0,dist=0;
    map<U,int> deltas;
    map<int,int> periods;
};
struct Last{int t=0,period=0;U pc=0;};
int main(int argc,char**argv){
    assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);Stream f(argv[1]);Rec r;
    unordered_map<U,Last> exact;unordered_map<U,int>writes;
    unordered_map<U,Stats> per;
    Stats total;
    Cache l0(8),l1(64),l2(1024),l3(16384);
    int itr=0,branches=0,back=0;
    U next=0;bool check=false;
    for(int i=1;i<=n;++i){
        if(!f.read(r))throw runtime_error("short trace at "+to_string(i));
        bool score=i>warm;
        if(check&&r.pc<next&&score)back++;
        check=r.taken;next=r.pc;
        if(score)branches+=r.branch;
        for(U a:r.rd)if(a){
            ++itr;
            auto&x=per[r.pc];auto&q=exact[a];
            bool h0=l0.hit(a,itr),h1=l1.hit(a,itr),h2=l2.hit(a,itr),h3=l3.hit(a,itr);
            bool repeated=q.t&&writes[a>>6]<q.t;
            int dist=i-q.t;
            U delta=a-x.last;
            if(score) {
                for(auto*z:{&x,&total}){
                    z->loads++;z->l0miss+=!h0;z->l1miss+=!h1;z->l2miss+=!h2;z->l3miss+=!h3;z->high+=a>>32!=0;
                    z->matched+=x.prior&&delta==x.stride;
                    z->stable+=x.prior&&delta==x.stride&&delta&&delta<=512;
                    z->same+=x.prior&&delta==0;
                    z->repeated+=repeated;
                    z->periodic+=repeated&&dist==q.period&&q.pc==r.pc;
                    z->recurrent+=repeated&&dist>128;
                    z->persist+=repeated&&dist>128&&dist==q.period&&q.pc==r.pc;
                    z->evicted+=repeated&&!h1;
                    z->w32+=repeated&&dist<=32;
                    z->w64+=repeated&&dist<=64;
                    z->w128+=repeated&&dist<=128;
                    z->w256+=repeated&&dist<=256;
                    z->w512+=repeated&&dist<=512;
                }
                x.deltas[delta]++;if(repeated)x.periods[dist]++;
            }
            q={i,dist,r.pc};x.last=a;x.prior=i;x.stride=delta;
        }
        for(U a:r.wr)if(a){
            ++itr;
            writes[a>>6]=i;
            l0.hit(a,itr);l1.hit(a,itr);l2.hit(a,itr);l3.hit(a,itr);
            if(score){total.stores++;total.high+=a>>32!=0;}
        }
    }
    vector<pair<U,Stats*>> order;
    for(auto&[pc,s]:per)order.emplace_back(pc,&s);
    sort(order.begin(),order.end(),[](auto&a,auto&b){return a.second->loads>b.second->loads;});
    order.insert(order.begin(),{0,&total});
    int rank=0;
    for(auto&[pc,p]:order){
        if(rank>12)break;
        auto&x=*p;
        pair<U,int> stride{0,0};for(auto&kv:x.deltas)if(kv.second>stride.second)stride=kv;
        pair<int,int> pd{0,0};for(auto&kv:x.periods)if(kv.second>pd.second)pd=kv;
        cout<<argv[2]<<','<<rank++<<','<<pc<<','<<n-warm<<','<<branches<<','<<back<<','<<per.size()<<','<<x.loads<<','<<total.stores<<','<<x.high<<','<<x.l0miss<<','<<x.l1miss<<','<<x.l2miss<<','<<x.l3miss<<','<<x.matched<<','<<x.stable<<','<<x.same<<','<<x.repeated<<','<<x.periodic<<','<<x.recurrent<<','<<x.persist<<','<<x.evicted<<','<<x.w32<<','<<x.w64<<','<<x.w128<<','<<x.w256<<','<<x.w512<<','<<int64_t(stride.first)<<','<<stride.second<<','<<pd.first<<','<<pd.second<<'\n';
    }
}
