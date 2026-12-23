#include "trace26.hh"
#include <bit>
// Value screen with fixed feedback delay in *instructions*. All predictor state is unbounded.
// Ages, dynamic offset relations, and size are explicit. No load's data enters a prediction before age.
struct Event {
    int t; U pc,ea,v,h; int size; bool wr,scalar,miss,critical=false;
};
struct Track {
    U last=0;
    int run=0;
    void update(U x){run=last==x?std::min(255,run+1):1;last=x;}
};
struct Vtrack {
    Track val,stride,avd;
    int inflight=0;
    void update(const Event&e){
        if(val.run)stride.update(e.v-val.last);
        avd.update(e.v-e.ea);
        val.update(e.v);--inflight;assert(inflight>=0);
    }
};
U hash64(U x){x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
struct Diff {Track byEA,byV,toEA;};
struct Prediction {
    U value=0;
    int conf=0;
    void offer(U v,int c){if(c>conf){value=v;conf=c;}}
};
struct Result {
    U count=0,hit=0,miss=0,novel=0,novel_bad=0,novel_crit=0,novel_slow=0,novel_unique=0,novel_unique_bad=0,novel_fresh=0,novel_fresh_bad=0;
    void tally(const Prediction&p,const Event&e,bool base,bool unique,bool fresh){
        bool good=p.value==e.v;
        ++count;hit+=good;miss+=!good;
        if(!base){
            novel+=good;novel_bad+=!good;novel_crit+=good&&e.critical;novel_slow+=good&&e.miss;
            novel_unique+=good&&unique;novel_unique_bad+=!good&&unique;
            novel_fresh+=good&&fresh;novel_fresh_bad+=!good&&fresh;
        }
    }
};
constexpr int HT=4;
constexpr int Hwidth[]={0,4,12,24};
constexpr int MOD=7;
constexpr const char* modes[]={"last","stride","avd","cross_ea","cross_value","address_replay","base"};
constexpr int THR[]={4,8,16,32};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int delay=argc>5?atoi(argv[5]):32,span=argc>6?atoi(argv[6]):64;
    assert(delay>=0 && delay<=512 && warm>=512 && span>0 && span<=512);
    std::vector<Event> m;
    m.reserve(total/2);
    U h=0;
    Cache<64,8> l1;
    int from[256];std::fill_n(from,256,-1);
    iterate26(argv[1],total,[&](const V2&v,int n){
        const auto &r=v.r;
        int parent=-1;
        for(auto reg:r.src) if(reg && reg!=26 && from[reg]>=0 && m[from[reg]].t>=n-32){
            if(r.rd[0] || (r.br && v.kind==2)) m[from[reg]].critical=true;
            parent=std::max(parent,from[reg]);
        }
        for(int w=0;w<2;w++)for(int k=0;k<(w?2:4);k++){
            U a=w?r.wr[k]:r.rd[k];if(!a)continue;
            int size=w?v.ws[k]:v.rs[k];U val=0;
            if(size<=8)memcpy(&val,w?v.wv[k]:v.rv[k],size);
            bool miss=!l1.access(a>>6);
            m.push_back({n,r.ip,a,val,h,size,bool(w),!w&&v.scalar(),miss});
            if(!w)parent=v.scalar()?int(m.size())-1:-1;
        }
        for(auto reg:r.dst) if(reg && reg!=26)from[reg]=parent;
        if(r.br)h=(h<<4)^(hash64(r.ip)&14)^r.tk;
    });
    std::array<std::unordered_map<U,Vtrack>,HT> models;
    std::unordered_map<U,std::unordered_map<U,Diff>> cross;
    std::unordered_map<U,std::pair<int,U>> memory;
    std::unordered_map<U,int> touched;
    std::vector<int> first(m.size());
    std::vector<const Event*> anchors;
    std::array<std::array<Result,4>,MOD> results{};
    auto key=[&](const Event&e,int j){return hash64(e.pc)^(e.h&((1ULL<<Hwidth[j])-1));};
    auto source=[&](int k){
        anchors.clear();
        int end=first[k];
        for(int j=end-1;j>=0 && j>=end-span;j--){
            const auto &a=m[j]; U id=a.pc*2+a.wr;
            if(touched[id]==k+1)continue;
            touched[id]=k+1; anchors.push_back(&a);
        }
        for(auto &a:anchors)touched[a->pc*2+a->wr]=0;
    };
    int at=0;U eligible=0,crit=0,cold=0;
    for(int i=0;i<int(m.size());i++){
        const auto &e=m[i];
        while(at<i && m[at].t+delay<e.t){
            const auto &t=m[at];
            if(t.size<=8)memory[t.ea]={t.size,t.v};
            if(t.scalar){
                for(int j=0;j<HT;j++)models[j][key(t,j)].update(t);
                auto &refs=cross[t.pc];source(at);
                for(auto a:anchors){
                    auto &tr=refs[a->pc*2+a->wr];
                    tr.byEA.update(t.v-a->ea);
                    tr.toEA.update(t.ea-a->ea);
                    if(a->size<=8)tr.byV.update(t.v-a->v);
                }
            }
            at++;
        }
        first[i]=at;
        if(!e.scalar)continue;
        std::array<Prediction,MOD> pred{};
        bool trivial=false;
        for(int j=0;j<HT;j++){
            auto &t=models[j][key(e,j)];
            U sv=t.val.last+t.stride.last*(t.inflight+1);
            pred[0].offer(t.val.last,t.val.run);
            pred[1].offer(sv,t.stride.run);
            pred[2].offer(e.ea+t.avd.last,t.avd.run);
            trivial|=(t.val.run && (t.val.last==e.v || e.ea+t.avd.last==e.v)) || (t.stride.run && sv==e.v);
            ++t.inflight;
        }
        pred[6]=pred[0];pred[6].offer(pred[1].value,pred[1].conf);
        if(e.t<warm)continue;
        eligible++;crit+=e.critical;cold+=e.miss;
        auto &refs=cross[e.pc];source(i);
        for(auto a:anchors){
            auto it=refs.find(a->pc*2+a->wr);if(it==refs.end())continue;
            const auto &tr=it->second;
            auto small=[](U d){return d<=4096 || 0-d<=4096;};
            if(small(tr.byEA.last)) pred[3].offer(a->ea+tr.byEA.last,tr.byEA.run);
            if(a->size<=8 && small(tr.byV.last))pred[4].offer(a->v+tr.byV.last,tr.byV.run);
            if(tr.toEA.run>=THR[0] && small(tr.toEA.last)){
                U ea=a->ea+tr.toEA.last;
                auto it=memory.find(ea);
                if(it!=memory.end() && it->second.first==e.size)pred[5].offer(it->second.second,tr.toEA.run);
            }
        }
        for(int z=0;z<4;z++){
            int cutoff=THR[z];
            for(int j=0;j<MOD;j++)if(pred[j].conf>=cutoff){
                bool base=pred[6].conf>=cutoff;
                bool unique=true;
                for(int k=2;k<=5;k++)if(k!=j && pred[k].conf>=cutoff) unique=false;
                results[j][z].tally(pred[j],e,base,unique,!trivial);
            }
        }
    }
    std::cout<<"program,roi,delay,span,eligible,critical,miss1,mode,cutoff,proposed,hit,miss,additional,additional_bad,add_critical,add_miss1,unique,unique_bad,fresh,fresh_bad\n";
    for(int j=0;j<MOD;j++)for(int z=0;z<4;z++){
        const auto &s=results[j][z];
        std::cout<<argv[2]<<","<<total-warm<<","<<delay<<","<<span<<","<<eligible<<","<<crit<<","<<cold<<","<<modes[j]<<","<<THR[z];
        for(U v:{s.count,s.hit,s.miss,s.novel,s.novel_bad,s.novel_crit,s.novel_slow,s.novel_unique,s.novel_unique_bad,s.novel_fresh,s.novel_fresh_bad})std::cout<<","<<v;
        std::cout<<"\n";
    }
}
