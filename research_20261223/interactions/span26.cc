#include "trace26.hh"
// Structural value provenance. Deliberately optimistic per-PC/path tables update in architectural order.
// Reporting only aggregate counts. Values are used in memory to test relationships, never output.
struct L {
    int t;
    U pc,ea,value;
    int size;
    bool wr,scalar;
    U path=0;
    bool l1=false,l2=false,consumer=false;
};
struct Last {
    U v=0,ea=0,delta=0,avd=0;
    int n=0;
    unsigned matches(const L &r) const {
        return unsigned(n>0 && v==r.value) | (unsigned(n>=2 && v+delta==r.value)<<1) |
          (unsigned(n>0 && r.ea+avd==r.value)<<2);
    }
    void train(const L &r){delta=r.value-v;avd=r.value-r.ea;ea=r.ea;v=r.value;n++;}
};
static U mix(U k){
    k=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;k=(k^(k>>27))*0x94d049bb133111ebULL;return k^(k>>31);
}
struct Stats{
    U n=0,last=0,stride=0,avd=0,path=0,hard=0,far=0,clean=0,noval=0;
    U exactea=0,near64=0,near512=0,near4k=0,closeval=0,prior=0,reload=0,loadother=0,storeother=0;
    U novel=0,novel64=0,novel64cons=0,novel64l1=0,novel64l2=0;
    U future=0,consumer=0,l1=0,l2=0;
    void print(){
        for(U x:{n,last,stride,avd,path,hard,far,clean,noval,exactea,near64,near512,near4k,closeval,prior,reload,loadother,storeother,novel,novel64,novel64cons,novel64l1,novel64l2,future,consumer,l1,l2}) std::cout<<","<<x;
    }
};
U gap(U a,U b){return a>b?a-b:b-a;}
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int delay=argc>5?atoi(argv[5]):32;
    assert(delay>=0 && delay<512 && warm>=512);
    std::unordered_map<U,Last> table;
    std::array<std::unordered_map<U,Last>,3> hist;
    std::array<int,256> dep; dep.fill(-1);
    std::vector<L> m; m.reserve(total/2);
    U path=0;
    Cache<64,8> l1; Cache<1024,8> l2;
    iterate26(argv[1],total,[&](const V2 &v,int t){
        auto &r=v.r;
        int parent=-1;
        for(auto s:r.src)if(s && s!=26) {
            auto ix=dep[s];
            if(ix>=0 && m[ix].t>=t-32){
                if(r.rd[0] || (r.br && v.kind==2)) m[ix].consumer=true;
                parent=std::max(parent,ix);
            }
        }
        for(int w=0;w<2;w++)for(int k=0;k<(w?2:4);k++){
            U ea=w?r.wr[k]:r.rd[k];
            if(!ea)continue;
            U value=0;int sz=w?v.ws[k]:v.rs[k];
            if(sz<=8)memcpy(&value,w?v.wv[k]:v.rv[k],sz);
            bool miss1=!l1.access(ea>>6);
            bool miss2=miss1&&!l2.access(ea>>6);
            m.push_back({t,r.ip,ea,value,sz,bool(w),!w && v.scalar(),path,miss1,miss2});
            if(!w)parent=v.scalar()?int(m.size())-1:-1;
        }
        for(auto d:r.dst) if(d && d!=26)dep[d]=parent;
        if(r.br)path=(path<<4)^(mix(r.ip)&14)^r.tk;
    });
    Stats stats[3];
    for(int ix=0;ix<int(m.size());ix++){
        const auto &r=m[ix];
        if(!r.scalar)continue;
        auto &s=stats[r.size==8 ? (r.value>=65536 && r.value<(1ULL<<48)?0:1) : 2];
        auto &base=table[r.pc];
        unsigned easy=base.matches(r);base.train(r);
        bool pathmatch=false;
        for(int j=0;j<3;j++){
            U k=mix(r.pc)^(r.path&((1ULL<<(4<<j))-1));
            auto &n=hist[j][k]; pathmatch|=n.matches(r);n.train(r);
        }
        if(r.t<warm)continue;
        s.n++;s.last+=bool(easy&1); s.stride+=bool(easy&2);s.avd+=bool(easy&4);s.path+=pathmatch;
        if(easy || pathmatch) continue;
        s.hard++;s.l1+=r.l1;s.l2+=r.l2;s.consumer+=r.consumer;
        U nearest=~0ULL,nearv=~0ULL;
        bool alias=false,reload=false,prev=false,loadother=false,storeother=false;
        for(int j=ix-1;j>=0 && r.t-m[j].t<=512;j--){
            const auto&p=m[j];
            if(p.wr && std::max(p.ea,r.ea)<std::min(p.ea+p.size,r.ea+r.size) && r.t-p.t<=256) alias=true;
            if(p.size<=8 && p.value==r.value){
                prev=true;reload|=p.ea==r.ea;
                if(p.ea!=r.ea){loadother|=!p.wr;storeother|=p.wr;}
            }
            if(r.t-p.t<=delay)continue;
            nearest=std::min(nearest,gap(p.ea,r.value));
            if(p.size<=8)nearv=std::min(nearv,gap(p.value,r.value));
        }
        s.far+=!alias;s.clean+=!alias && !reload;s.noval+=!prev;
        s.exactea+=nearest==0; s.near64+=nearest<=64; s.near512+=nearest<=512;s.near4k+=nearest<=4096;
        s.closeval+=nearv<=64;s.prior+=prev;s.reload+=reload;s.loadother+=loadother;s.storeother+=storeother;
        bool novel=!alias && !prev;
        s.novel+=novel;
        if(novel && nearest<=64){
            s.novel64++;s.novel64cons+=r.consumer;s.novel64l1+=r.l1;s.novel64l2+=r.l2;
        }
        bool future=false;
        for(int j=ix+1;j<int(m.size()) && m[j].t-r.t<=128;j++) future|=gap(m[j].ea,r.value)<=256;
        s.future+=future;
    }
    std::cout<<"program,delay,roi,group,n,last,stride,avd,path,hard,nostore,noreload,nopriorvalue,exactea,near64,near512,near4k,closevalue,priorvalue,reload,loadother,storeother,novel,novel64,novel64cons,novel64l1,novel64l2,future,consumer,l1,l2\n";
    for(int j=0;j<3;j++){
        std::cout<<argv[2]<<","<<delay<<","<<total-warm<<","<<(j==0?"ptr":j==1?"other8":"small");
        stats[j].print();std::cout<<"\n";
    }
}
