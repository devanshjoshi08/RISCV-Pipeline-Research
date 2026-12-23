// Counterfactual longest paths on a correct-path macro-instruction DAG.
// No squash or verification penalty, wrong proposals provide no benefit.
// Controls have separate tables and the same source/readiness rules.
#include "link26.hh"
using namespace links;
constexpr int DEPTH=64;
struct LagContext {
    struct Entry {
        uint32_t last=0;
        int score()const{return last>>16;}
        void train(U d){
            if(d>4096&&0-d>4096){last=0;return;}
            int c=((last&0xffff)==uint16_t(d))?std::min(255,score()+1):1;
            last=(uint32_t(c)<<16)|uint16_t(d);
        }
    };
    Entry slots[2][DEPTH]{};
};
struct Lag {
    const std::vector<Ref>&q;
    std::vector<int> reads,back;
    std::unordered_map<U,LagContext> lags[4];
    Lag(const std::vector<Ref>&refs):q(refs){
        for(int i=0;i<q.size();i++){
            back.push_back(int(reads.size()));
            if(!q[i].write)reads.push_back(i);
        }
        back.push_back(int(reads.size()));
    }
    template<bool train>
    Out step(const Ref&t,int cut){
        Out best;
        for(int k=0;k<4;k++){
            auto &ctx=lags[k][Strong::key(t,k)];
            for(int group=0;group<2;group++){
                int end=group?back[t.begin]:t.begin;
                for(int j=0;j<std::min(DEPTH,end);j++){
                    auto &s=ctx.slots[group][j];
                    if(!train&&s.score()<std::max(cut,best.run))continue;
                    int i=group?reads[end-1-j]:end-1-j;
                    auto &a=q[i];
                    if(!a.valid()){if(train)s.last=0;continue;}
                    if(train)s.train(t.v-a.v);
                    else{
                        int d=int16_t(s.last&0xffff);
                        if(s.score()>best.run)best={i,s.score(),d,a.v+U(d)};
                    }
                }
            }
        }
        return best;
    }
};
struct Pred {
    int n=-2;
    bool good=false,delta=false,distinct=false,disjoint=false;
    bool supplied()const{return n!=-2;}
};
struct Bundle {
    enum {BASE,CLOAK,EQUAL,POSITION,FULLPOS,DELTA,NUM};
    Pred p[NUM];
    int idx=-1;
};
enum Policy {NONE,BASE,CLOAK,EQUAL,POS,FULLPOS,DELTA,UNION,PLUS,IDEAL,NUMLANES};
constexpr const char* names[]={"none","base","rar","eq","pos","fullpos","delta","union","plus","ideal"};
Pred select(const Bundle&b,Policy x,int*which=nullptr){
    int j=-1;
    if(x==NONE)return {};
    if(x==IDEAL)return Pred{-1,true,false,false,false};
    if(b.p[Bundle::BASE].supplied())j=Bundle::BASE;
    else if(x>=UNION){
        for(int k=1;k<Bundle::NUM-(x==UNION);k++)if(b.p[k].supplied()){j=k;break;}
    }else j=int(x)-1;
    if(which)*which=j;
    return j<0?Pred{}:b.p[j];
}
struct Op {
    int src[4]={-1,-1,-1,-1};
    int raw[4]={-1,-1,-1,-1};
    int k=-1,leader=-1;
    uint8_t lat=1;
    bool load=false,store=false,branch=false;
};
struct Timing {
    int d=0,e=0,r=0,c=0;
    unsigned char mark=0;
    enum {D=1,E=2,R=4,C=8,CHAIN=16,ANYUSE=32,CHAIN2=64};
};
struct Report {
    U proposed=0,good=0,wrong=0,timely=0,earlier=0,hit=0,used=0,usedhit=0,chain=0,chainhit=0,chain2=0,crit=0,crit_hit=0,crit_chain=0,crit_chainhit=0,crit_chain2=0,crit_xd=0;
    void report(const char*pr,int roi,int lag,int view,int cut,int w,int rob,int miss,Policy pol,int cycles)const{
        std::cout<<pr<<","<<roi<<","<<lag<<","<<view<<","<<cut<<","<<w<<","<<rob<<","<<miss<<","<<names[pol]<<","<<cycles;
        for(U x:{proposed,good,wrong,timely,earlier,hit,used,usedhit,chain,chainhit,chain2,crit,crit_hit,crit_chain,crit_chainhit,crit_chain2,crit_xd})std::cout<<","<<x;
        std::cout<<"\n";
    }
};
int doneTime(const Timing&r){return r.e;}
int early(const Pred&p,const std::vector<Timing>&t,int d){
    if(!p.supplied())return INT_MAX;
    return std::max(d+1,p.n<0?0:doneTime(t[p.n])+int(p.delta));
}
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int lag=argc>5?atoi(argv[5]):32,view=argc>6?atoi(argv[6]):lag,cut=argc>7?atoi(argv[7]):32;
    int w=argc>8?atoi(argv[8]):6,rob=argc>9?atoi(argv[9]):320,miss=argc>10?atoi(argv[10]):12;
    bool merge=argc>11?atoi(argv[11]):false;
    const bool debug=std::getenv("TRACE_LINKS");
    std::unordered_map<U,int> lastfill;
    assert(lag>=view&&view>=0&&w>0&&rob>0&&warm>0&&cut>0);
    std::vector<Ref> q;q.reserve(total/2);
    std::vector<Op> ops(total);
    std::vector<Bundle> bundles;bundles.reserve(total/4);
    Cache<64,8> l1;
    Cache<1024,8> l2;
    int from[256];std::fill_n(from,256,-1);
    U hist=0;
    std::unordered_map<U,int> rb;
    int erase=0;
    iterate26(argv[1],total,[&](const V2&v,int n){
        const auto &r=v.r;auto &o=ops[n];
        o.branch=r.br;
        for(int k=0;k<4;k++)if(r.src[k]&&r.src[k]!=26)o.src[k]=from[r.src[k]];
        for(auto rdst:r.dst)if(rdst&&rdst!=26)from[rdst]=n;
        while(erase<q.size()&&q[erase].n+rob<n){
            auto &a=q[erase++];
            if(a.write)for(U x=a.ea;x<a.ea+a.size;x++){
                auto it=rb.find(x);if(it!=rb.end()&&it->second==a.n)rb.erase(it);
            }
        }
        for(int k=0;k<6;k++){
            bool wr=k>=4;
            U ea=wr?r.wr[k-4]:r.rd[k];if(!ea)continue;
            int bytes=wr?v.ws[k-4]:v.rs[k];U val=0;
            if(bytes<=8)memcpy(&val,wr?v.wv[k-4]:v.rv[k],bytes);
            bool cold=!l1.access(ea>>6);bool far=cold&&!l2.access(ea>>6);
            if(merge){
                if(cold)lastfill[ea>>6]=wr?-1:n;
                else if(!wr){auto it=lastfill.find(ea>>6);if(it!=lastfill.end()&&it->second<n&&it->second>n-rob)o.leader=it->second;}
            }
            if(!wr){
                o.load=true;
                o.lat=std::max(int(o.lat),cold?(far?miss:12):4);
                for(U x=ea;x<ea+bytes;x++){
                    auto it=rb.find(x);if(it==rb.end())continue;
                    for(auto &a:o.raw)if(a<0||a==it->second){a=it->second;break;}
                }
            }else{for(U x=ea;x<ea+bytes;x++)rb[x]=n;o.store=true;}
            q.push_back({r.ip,ea,val,hist,n,bytes,-1,hash(r.ip*2+wr),hash(r.ip),wr,!wr&&v.scalar(),cold,r.has(6)});
            if(q.back().target){
                o.k=bundles.size();bundles.emplace_back();bundles.back().idx=q.size()-1;
            }
        }
        if(r.br) hist=hist*16^(mix(r.ip)&14)^r.tk;
    });
    {
        Strong base;Bank dispatch(q,256,0,false),train(q,256,256,true);
        std::vector<Table> tab;
        for(int j=0;j<=DEL;j++)tab.emplace_back(Mode(j),1024,2);
        Lag g(q);int commit=0;
        for(auto &t:q){
            if(!t.target)continue;
            while(q[commit].n+lag<t.n){
                auto &a=q[commit++];
                if(!a.target)continue;
                while(train.at<a.begin)train.add();
                assert(train.at==a.begin);
                base.feedback(a);
                for(auto &table:tab)table.feedback(train,a,false);
                g.step<true>(a,cut);
            }
            while(q[dispatch.at].n+view<t.n)dispatch.add();
            t.begin=dispatch.at;
            auto &b=bundles[ops[t.n].k];
            auto save=[&](Out p,int j){
                if(p.run<cut)return;
                Pred z{-1,p.value==t.v,bool(p.delta),false,false};
                if(p.index>=0){
                    const auto &a=q[p.index];assert(a.n<t.n);
                    z.n=a.n;z.distinct=a.pc!=t.pc&&a.ea!=t.ea;
                    z.disjoint=a.pc!=t.pc&&(a.ea+a.size<=t.ea||t.ea+t.size<=a.ea);
                }
                b.p[j]=z;
            };
            save(base.predict(t),Bundle::BASE);
            for(int j=0;j<=DEL;j++)save(tab[j].predict(dispatch,t),j==DEL?Bundle::DELTA:j+1);
            save(g.step<false>(t,cut),Bundle::FULLPOS);
        }
    }
    std::vector<Timing> times(total);
    std::cout<<"program,roi,lag,view,cut,width,rob,miss,policy,cycles,proposed,good,wrong,timely,earlier,hit,used,usedhit,chain,chainhit,chain2,crit,crit_hit,crit_chain,crit_chainhit,crit_chain2,crit_xd\n";
    for(int pol=0;pol<NUMLANES;pol++){
        // A lane's proposal counts cover extra proposals beyond its comparison point.
        // BASE vs NONE, UNION vs BASE, PLUS vs UNION. Others vs BASE.
        auto policy=Policy(pol);
        auto ref=policy==PLUS?UNION:(policy==BASE||policy==IDEAL?NONE:BASE);
        for(int n=0;n<total;n++){
            auto &o=ops[n];auto &u=times[n];
            u={};
            u.d=std::max({n?times[n-1].d:0,n>=w?times[n-w].d+1:0,n>=rob?times[n-rob].c+1:0});
            int issue=u.d+2;
            for(auto x:o.src)if(x>=0)issue=std::max(issue,times[x].r);
            for(auto x:o.raw)if(x>=0)issue=std::max(issue,times[x].e);
            u.e=issue+o.lat;if(o.leader>=0)u.e=std::max(u.e,times[o.leader].e);u.r=u.e;
            if(o.k>=0){
                auto p=select(bundles[o.k],policy);
                if(p.good)u.r=std::min(u.e,early(p,times,u.d));
            }
            u.c=std::max({u.e+1,n?times[n-1].c:0,n>=w?times[n-w].c+1:0});
        }
        int cycles=times.back().c-times[warm-1].c;
        // For exact critical node counts on each reference graph, walk back from end retirement.
        times.back().mark|=Timing::C;
        for(int n=total-1;n>=warm;n--){
            auto &o=ops[n];auto &u=times[n];auto *t=times.data();
            if(u.mark&Timing::C){
                if(u.c==u.e+1)u.mark|=Timing::E;
                if(n&&u.c==t[n-1].c)t[n-1].mark|=Timing::C;
                if(n>=w&&u.c==t[n-w].c+1)t[n-w].mark|=Timing::C;
            }
            if(u.mark&Timing::R){
                if(u.r==u.e)u.mark|=Timing::E;
                else{
                    auto p=select(bundles[o.k],policy);
                    if(u.r==u.d+1)u.mark|=Timing::D;
                    if(p.n>=0&&u.r==t[p.n].e+int(p.delta))t[p.n].mark|=Timing::E;
                }
            }
            if(u.mark&Timing::E){
                if(o.leader>=0&&u.e==t[o.leader].e)t[o.leader].mark|=Timing::E;
                auto issue=u.e-o.lat;
                if(issue==u.d+2)u.mark|=Timing::D;
                for(auto x:o.src)if(x>=0&&issue==t[x].r)t[x].mark|=Timing::R;
                for(auto x:o.raw)if(x>=0&&issue==t[x].e)t[x].mark|=Timing::E;
            }
            if(u.mark&Timing::D){
                if(n&&u.d==t[n-1].d)t[n-1].mark|=Timing::D;
                if(n>=w&&u.d==t[n-w].d+1)t[n-w].mark|=Timing::D;
                if(n>=rob&&u.d==t[n-rob].c+1)t[n-rob].mark|=Timing::C;
            }
            for(auto x:o.src)if(x>=0){
                t[x].mark|=Timing::ANYUSE;
                if(o.load||(!o.store&&(u.mark&Timing::CHAIN)))t[x].mark|=Timing::CHAIN;
                if((o.load&&(u.mark&Timing::CHAIN))||(!o.store&&(u.mark&Timing::CHAIN2)))t[x].mark|=Timing::CHAIN2;
            }
        }
        // Proposed values are scored on their reference's graph, not their own altered graph.
        // Save a compact reference copy for the next policies.
        static std::vector<Timing> no,pc,un;
        if(policy==NONE)no=times;
        if(policy==BASE)pc=times;
        if(policy==UNION)un=times;
        const auto&pre=ref==NONE?no:ref==UNION?un:pc;
        Report s;
        if(policy!=NONE)for(const auto &b:bundles){
            const auto &a=q[b.idx];if(a.n<warm)continue;
            auto p=select(b,policy);if(!p.supplied()||select(b,ref).supplied())continue;
            s.proposed++;s.good+=p.good;s.wrong+=!p.good;
            auto &u=pre[a.n];int eta=early(p,pre,u.d);
            if(!p.good||eta>=u.e)continue;
            s.timely++;s.earlier+=u.e-eta;s.hit+=!a.miss;
            bool used=u.mark&Timing::ANYUSE,chain=u.mark&Timing::CHAIN,chain2=u.mark&Timing::CHAIN2;
            s.used+=used;s.usedhit+=used&&!a.miss;s.chain+=chain;s.chainhit+=chain&&!a.miss;s.chain2+=chain2;
            if(u.mark&Timing::R){
                if(debug&&policy==PLUS){
                    std::cerr<<a.n<<","<<std::hex<<a.pc<<","<<a.ea<<","<<a.v<<std::dec<<","<<int(ops[a.n].lat)<<","<<u.e-eta<<","<<p.n;
                    auto it=std::lower_bound(q.begin(),q.end(),p.n,[](const auto&x,int n){return x.n<n;});
                    if(it!=q.end())std::cerr<<","<<std::hex<<it->pc<<","<<it->ea<<","<<it->v<<std::dec<<","<<it->write;
                    std::cerr<<"\n";
                }
                s.crit++;s.crit_hit+=!a.miss;s.crit_chain+=chain;s.crit_chainhit+=chain&&!a.miss;
                s.crit_chain2+=chain2;s.crit_xd+=p.disjoint&&p.delta;
            }
        }
        s.report(argv[2],total-warm,lag,view,cut,w,rob,miss,policy,cycles);
    }
}
