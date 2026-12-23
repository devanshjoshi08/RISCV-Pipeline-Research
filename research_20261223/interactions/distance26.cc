#include <unordered_set>
#include "hints26.hh"
using namespace fill;
struct Fenwick {
    std::vector<int> data;
    std::unordered_map<U,int> last;
    int active=0;
    Fenwick(int N):data(N+1){}
    void add(int pos,int step){for(;pos<data.size();pos+=pos&-pos)data[pos]+=step;}
    int below(int pos)const{int v=0;for(;pos;pos-=pos&-pos)v+=data[pos];return v;}
    int access(U key,int n){
        int &slot=last[key];
        int result=slot?active-below(slot)+1:INT_MAX;
        if(slot)add(slot,-1);else active++;
        slot=n+1;add(slot,1);
        return result;
    }
};
struct Distance {int word=INT_MAX,line=INT_MAX,age=INT_MAX,local=INT_MAX,filtered=INT_MAX;U pc=0;bool write=false;};
struct Gated:Observer {
    const summary::Map &meta;
    const std::vector<Distance>&dist;
    int lag,capacity,filter,redirects=0;
    Gated(const summary::Map&m,const std::vector<Distance>&records,int wait,int n,int mode):
        meta(m),dist(records),lag(wait),capacity(n),filter(mode){}
    void redirect(Kernel&k)override{
        int n=k.recovery;
        auto &row=meta.i.rows[n];
        for(int j=0;j<row.candidates.size();j++){
            auto &g=row.candidates[j];auto &s=meta.bybranch[n][j];auto &v=k.info[g.n];
            if(!v.issued||v.out||v.issued+lag>k.tick||!g.b||s.abcok||!s.exact||s.latest+320>=g.n)continue;
            auto&q=dist[g.n];
            int position=filter==0?q.word:filter==1?q.filtered:1;
            if(position>capacity)continue;
            if(n>=meta.i.c.warm)redirects++;
            k.recovery=-1;k.allowed=k.tick+meta.i.c.penalty;return;
        }
    }
};
int main(int argc,char**argv){
    assert(argc>=3);Config c;c.total=argc>3?atoi(argv[3]):1800000;c.warm=argc>4?atoi(argv[4]):1000000;
    Dataset d(argv[1],c);hint::Index index(argv[1],d,c);summary::Map m(argv[1],index);
    auto &h=d.h;
    Policy ref{"broadcast",ALL,0};Kernel core(d,c,ref);int elapsed=core.run();
    std::vector<U> branch(c.total);iterate26(argv[1],c.total,[&](const V2&v,int n){if(v.r.br)branch[n]=v.r.ip;});
    std::vector<Distance> distances(c.total);
    std::unordered_map<U,int> last;
    std::unordered_map<U,int> clock;
    std::unordered_set<U> sources;
    // Hindsight filter only. These PCs ever produced a previously seen exact value for a relevant candidate.
    for(int n=c.warm;n<c.total;n++)if(h.ops[n].miss){
        auto &row=index.rows[n];for(int j=0;j<row.candidates.size();j++){
            auto &g=row.candidates[j];auto &s=m.bybranch[n][j];
            if(!g.b||!s.exact||s.latest+320>=g.n||s.abcok)continue;
            auto &v=core.info[g.n];
            if(v.out<=std::max(core.info[n].dis+1,v.issued+4))continue;
            for(int k=h.ops[s.latest].first;k<h.q.size()&&h.q[k].n==s.latest;k++)sources.insert(h.q[k].pc*2+h.q[k].write);
        }
    }
    Fenwick word(h.q.size()),lines(h.q.size()),filter(h.q.size());
    std::vector<int> ordinal(h.q.size());
    for(int j=0;j<h.q.size();j++){
        auto&r=h.q[j];
        U key=r.ea*128+r.size,pc=r.pc*2+r.write;
        ordinal[j]=++clock[pc];
        int w=word.access(key,j),l=lines.access(r.ea>>6,j),f=INT_MAX;
        if(!r.write){
            auto &q=distances[r.n];q.word=w;q.line=l;
            auto it=last.find(key);
            if(it!=last.end()){
                auto&prev=h.q[it->second];q.age=r.n-prev.n;q.pc=prev.pc;q.write=prev.write;
                q.local=clock[prev.pc*2+prev.write]-ordinal[it->second]+1;
            }
            auto from=filter.last.find(key);
            if(from!=filter.last.end())q.filtered=filter.active-filter.below(from->second)+1;
        }
        if(sources.contains(pc))f=filter.access(key,j);
        (void)f;last[key]=j;
    }
    if(std::getenv("GATE")){
        std::cout<<"name,roi,mode,cycles,lag,slots,filter,redirects\n";
        std::cout<<argv[2]<<","<<c.total-c.warm<<",base,"<<elapsed<<",0,0,0,0\n";
        for(int wait:{4,8,10})for(int mode=0;mode<3;mode++)for(int slots:{2048,8192}){
            if(mode==2&&slots==8192)continue;
            Gated obs(m,distances,wait,slots,mode);Kernel replay(d,c,ref);replay.obs=&obs;
            int cycles=replay.run();
            std::cout<<argv[2]<<","<<c.total-c.warm<<","<<(mode==0?"word":mode==1?"oracle":"all")<<slots<<"_"<<wait<<","<<cycles<<","<<wait<<","<<slots<<","<<mode<<","<<obs.redirects<<"\n";
        }
        return 0;
    }
    std::cout<<"name,roi,elapsed,branch,reader,source,size,write,zero,maskzero,mode,age,line,word,filtered,local,left,abc,source_count\n";
    bool any=false;
    for(int n=c.warm;n<c.total;n++)if(h.ops[n].miss){
        auto &row=index.rows[n];
        for(int j=0;j<row.candidates.size();j++){
            auto &g=row.candidates[j];auto &s=m.bybranch[n][j];auto &v=core.info[g.n];
            int left=v.out-std::max(core.info[n].dis+1,v.issued+4);
            if(!g.b||left<=0||!s.exact||s.latest+320>=g.n)continue;
            auto&r=h.q[h.ops[g.n].first];auto &q=distances[g.n];
            std::cout<<argv[2]<<","<<c.total-c.warm<<","<<elapsed<<","<<branch[n]<<","<<r.pc<<","<<q.pc<<","<<r.size<<","<<q.write<<","<<(r.v==0)<<","<<g.z<<","<<s.store<<","<<q.age<<","<<q.line<<","<<q.word<<","<<q.filtered<<","<<q.local<<","<<left<<","<<s.abcok<<","<<sources.size()<<"\n";
            any=true;
        }
    }
    if(!any)std::cout<<argv[2]<<","<<c.total-c.warm<<","<<elapsed<<",0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0\n";
}
