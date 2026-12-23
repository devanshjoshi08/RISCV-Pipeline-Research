#include "path_mdp.h"
#include <unordered_map>
#include <deque>
#include <map>
#include <iostream>
using namespace std;
struct Mem {
   int n=0;
   u64 pc=0,ea=0,data=0;
   int size=0;
   bool known=false,scalar=false,stack=false;
   int reg=-1,writer=-1;
   bool overlap(const Inst& a) const {return ea < a.ea+a.size && a.ea < ea+size;}
   bool covers(const Inst& a) const {return ea<=a.ea && a.ea+a.size<=ea+size;}
   bool equal(const Inst& a) const {return scalar && a.scalar() && size==a.size && data==a.value[a.first()];}
   bool same(const Inst& a) const {return ea==a.ea && size==a.size;}
};
struct Last {
   u64 value=0,delta=0,ea=0;
   int n=0,store_pc=0,num=0;
};
struct Pending {int t; MDP::Pred pred;int dist;bool smb;};
struct Stats {
#define FIELDS(F) F(insn) F(ld) F(st) F(unusual_store) F(conflict) F(cover) F(aligned) F(exact) F(partial) F(pred_conflict) F(hit) F(false_pos) F(false_neg) F(wrong_dist) F(smb) F(smb_ok) F(smb_bad) F(smb_wrongpc) F(smb_equiv) F(smb_stack) F(smb_ok_residual) F(smb_check) F(smb_mismatch) F(stack) F(rd_scalar) F(eq_self) F(eq_arch) F(reuse) F(reuse_changed) F(reuse_stack) F(reuse_diffpc) F(reuse_diffpc_changed) F(reuse_nolvp) F(reuse_silent) F(reuse_match_bad) F(same_rename) F(same_rename_st) F(same_rename_ld) F(observed_lvp) F(observed_stride) F(observed_avd) F(miss_lvp_all) F(miss_lvp_raw) F(miss_lvp_arch) F(miss_lvp_mem) F(miss_lvp_st) F(miss_lvp_st_noraw) F(miss_lvp_ld) F(miss_lvp_rar) F(miss_lvp_diffpc) F(miss_lvp_rare) F(miss_lvp_rare_ld) F(miss_lvp_rare_st)
#define DECL(x) u64 x=0;
    FIELDS(DECL)
    static void header() {
         cout<<"bench,window,sq,lag";
#define HEADER(x) cout<<"," #x;
         FIELDS(HEADER)
         cout<<"\n";
    }
    void print(const string& id,int W,int S,int lag) {
         cout<<id<<","<<W<<","<<S<<","<<lag;
#define VALUE(x) cout<<","<<x;
         FIELDS(VALUE)
         cout<<endl;
    }
};
static void run(const string& id,const string& f,int W,int S,int lag,int skip,int end) {
    Reader r(f);
    Inst a;
    MDP mdp; History history;
    Stats stats,discard;
    std::deque<Mem> stores,loads;
    std::deque<Pending> pending;
    std::unordered_map<u64, Last> per_pc;
    std::unordered_map<u64, int> last_store, last_load;
    
    u64 reg[66]{}; int ver[66]{};
    ver[65]=1;
    int n=0;
    while(n<end && r.next(a)) {
        ++n;
        auto& s=n<=skip?discard:stats; s.insn++;
        while(!pending.empty() && pending.front().t<=n) {
           auto &e=pending.front();mdp.update(e.pred,e.dist,e.smb);pending.pop_front();
        }
        while(!stores.empty() && n-stores.back().n>=W)stores.pop_back();
        while(!loads.empty() && n-loads.back().n>=W)loads.pop_back();
        history.process(a);
        if(a.store()||a.load()) {
            int addr=a.addr_inputs();
            bool single=addr==1;
            bool stack=addr && a.src[0]==31;
            int v=single?ver[a.src[0]]:-1;
            Mem m{n,a.pc,a.ea,0,a.size,false,false,stack,single?a.src[0]:-1,v};
            if(a.store()) {
                s.st++;s.unusual_store+=a.upd && a.base==255;
                if(a.ndata()==1 && a.size<=8 && (!a.upd || a.base!=255)) {
                    int rr=a.src[addr];
                    m.data=reg[rr]&mask(a.size); m.known=ver[rr]>0;m.scalar=(rr<32||rr==65);
                    if(m.known && m.scalar)last_store[m.data]=n;
                }
                stores.push_front(m);if((int)stores.size()>S) stores.pop_back();
            } else {
                s.ld++;s.stack+=stack;
                auto p=mdp.read(a.pc,history);
                int d=0;
                for(int j=0;j<(int)stores.size();j++)if(stores[j].overlap(a)){d=j+1;break;}
                auto *actual=d?&stores[d-1]:nullptr;
                bool aligned=actual && actual->covers(a) && a.ea==actual->ea;
                if(actual) {
                    s.conflict++;s.cover+=actual->covers(a);s.aligned+=aligned;
                    s.exact+=actual->same(a);s.partial+=!actual->covers(a);
                    if(single && actual->reg==a.src[0] && v==actual->writer && actual->same(a)) s.same_rename_st++;
                }
                pending.push_back({n+lag,p,d,aligned});
                bool live=p.dist>0 && p.dist<=(int)stores.size();
                s.pred_conflict+=live;
                if(live && p.dist==d) s.hit++;
                if(!d && live) s.false_pos++;
                if(d && !live) s.false_neg++;
                if(live && d && p.dist!=d) s.wrong_dist++;
                if(live && p.smb()) {
                    s.smb++;
                    const auto& guess=stores[p.dist-1];
                    bool good=p.dist==d && aligned;
                    s.smb_ok+=good;s.smb_bad+=!good;
                    s.smb_stack+=stack;
                    if(!good) {
                         s.smb_wrongpc+=actual && guess.pc!=actual->pc;
                         if(a.scalar() && guess.scalar && guess.known && a.size<=guess.size &&
                           (guess.data&mask(a.size))==(a.value[a.first()]&mask(a.size))) s.smb_equiv++;
                    }
                } else s.smb_ok_residual+=aligned;
                if(a.scalar()) {
                    s.rd_scalar++;int k=a.first(); u64 value=a.value[k]; int dest=a.dst[k];
                    m.scalar=m.known=true;m.data=value;
                    if(aligned && actual->known && actual->scalar) {
                       s.smb_check++;s.smb_mismatch+=((actual->data^value)&mask(a.size))!=0;
                    }
                    auto& t=per_pc[a.pc];
                    bool lp=t.num && value==t.value, stride=t.num>=2 && value==t.value+t.delta;
                    bool avd=t.num && value-a.ea==t.value-t.ea;
                    bool changed=t.num && value!=t.value;
                    
                    s.observed_lvp+=lp;s.observed_stride+=stride;s.observed_avd+=avd;
                    bool arch=false;
                    for(int j=0;j<31;++j)if(ver[j] && value==reg[j]) arch=true;
                    s.eq_arch+=arch;s.eq_self+=ver[dest] && value==reg[dest];
                    const Mem* l=nullptr;
                    for(const auto& e:loads)if(e.same(a) && e.scalar){l=&e;break;}
                    bool recent=l && (!actual || l->n>actual->n);
                    bool rar=recent && l->equal(a);
                    bool diffpc=rar && l->pc!=a.pc;
                    s.reuse+=rar;s.reuse_changed+=rar&&changed;s.reuse_stack+=rar&&stack;
                    s.reuse_diffpc+=diffpc;s.reuse_diffpc_changed+=diffpc&&changed;
                    
                    s.reuse_nolvp+=rar && !lp;
                    s.reuse_silent+=l && !recent && l->equal(a);
                    s.reuse_match_bad+=recent && !l->equal(a);
                    if(l && single && l->reg==a.src[0] && v==l->writer && l->same(a)) {
                       s.same_rename++;s.same_rename_ld+=rar;
                    }
                    if(!lp && !stride && !avd) {
                       s.miss_lvp_all++;s.miss_lvp_raw+=aligned;s.miss_lvp_arch+=arch;
                       bool st=last_store.count(value) && n-last_store[value]<W;
                       bool ld=last_load.count(value) && n-last_load[value]<W;
                       s.miss_lvp_mem+=st||ld;s.miss_lvp_st+=st;s.miss_lvp_ld+=ld;
                       s.miss_lvp_st_noraw+=st&&!actual;s.miss_lvp_rar+=rar;s.miss_lvp_diffpc+=diffpc;
                       bool rare=value>65535 && value<~65535ULL;
                       s.miss_lvp_rare+=rare;s.miss_lvp_rare_ld+=rare&&ld;s.miss_lvp_rare_st+=rare&&st;
                    }
                    last_load[value]=n;
                    t.delta=value-t.value;t.value=value;t.ea=a.ea;t.n=n;t.num++;
                }
                loads.push_front(m);
                if(loads.size()>192)loads.pop_back();
            }
        }
        for(int i=0;i<a.nout;i++)if(a.dst[i]!=65){reg[a.dst[i]]=a.value[i];ver[a.dst[i]]=n;}
    }
    require(n==end,"window too short");
    stats.print(id,W,S,lag);
}
int main(int argc,char** argv) try {
    require(argc>=7,"usage census WINDOW SQ LAG SKIP END id=trace.gz ...");
    Stats::header();
    for(int i=6;i<argc;i++) {
        string arg=argv[i];size_t sep=arg.find('=');require(sep!=string::npos,"need trace name");
        run(arg.substr(0,sep),arg.substr(sep+1),stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),stoi(argv[4]),stoi(argv[5]));
    }
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
