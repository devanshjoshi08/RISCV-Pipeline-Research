// First-pass issue-time and load criticality screen. Out-of-order earliest times
// under finite dispatch, ROB, SQ, LQ and commit. This model does not estimate IPC.
#include "path_mdp.h"
#include <array>
#include <deque>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
#include <memory>
using namespace std;
constexpr int W=512,SQ=114,LQ=192,F=6,C=8;
using Time=int;
struct Mem {
   Time commit=0, addr=0, data=0;
   u64 pc=0,ea=0,value=0;
   int seq=0,writer=-1,reg=-1,size=0;
   bool scalar=false,stack=false,single=false;
   bool overlaps(const Inst& a) const {return ea<a.ea+a.size && a.ea<ea+size;}
   bool equivalent(const Inst& a) const {return scalar && a.scalar() && size==a.size && ea==a.ea && value==a.value[a.first()];}
};
struct Pending {Time commit; MDP::Pred p;int dist;bool can;};
struct Summary {
#define DAG_STATS(F) F(insn) F(ld) F(st) F(cycles) F(raw) F(partial) F(live_partial) F(aligned) F(aligned_live) F(multi) F(blind_hazard) F(guarded) F(pred) F(wrong) F(danger) F(false_wait) F(false_cycles) F(need_wait) F(wait_cycles) F(h0) F(h1) F(h2) F(h4) F(h8) F(h16) F(h32) F(hbig) F(bypass) F(bypass_bad) F(bypass_hit) F(bypass_saved) F(rar) F(rar_diffpc) F(rar_chg) F(rar_base) F(rar_saved) F(rar_better) F(rar_slower) F(unready) F(unready_ld) F(ld_late) F(ld_available) F(addr_late) F(data_late) F(no_dep) F(bypass_dead)
#define DECLARE(x) long long x=0;
    DAG_STATS(DECLARE)
    static void header() {
       cout<<"trace,mode,backend";
#define HEAD(x) cout<<"," #x;
       DAG_STATS(HEAD)
       cout<<"\n";
    }
    void print(const string &trace,const string &mode,int setup) {
       cout<<trace<<","<<mode<<","<<setup;
#define PRINT(x) cout<<","<<x;
       DAG_STATS(PRINT)
       cout<<endl;
    }
};
struct Cache {
    struct Line {u64 tag=~0ULL;int last=-1;};
    Line lines[64][12]{};
    int access(u64 ea,int n,bool write) {
       auto &set=lines[(ea>>6)%64];
       int victim=0;
       for(int j=0;j<12;j++) {
          if(set[j].tag==(ea>>6)) {set[j].last=n;return 4;}
          if(set[j].last<set[victim].last) victim=j;
       }
       set[victim]={ea>>6,n};
       return write?1:12;
    }
};
enum Mode { IDEAL, PATH, NO_MDP, ALL_WAIT, SMB_PATH_CLEAN, SMB_IDEAL, RAR_IDEAL, BOTH_IDEAL, RAR_DIFF, RAR_BASE, RAR_CHANGED, RAR_NO_SMB, RAR_DUP, VAL_IDEAL, NUM_MODES };
const char* modes[NUM_MODES]={"ideal_mdp","path_mdp","no_mdp","wait_all","path_smb_clean","oracle_smb","oracle_rar","oracle_both","oracle_rar_diff","oracle_rar_base","oracle_rar_changed","oracle_rar_nostore","oracle_rar_self","oracle_scalar"};
struct Machine {
    Summary stats,warm;
    Mode mode;
    int setup=0;
    int reg[66]{},ver[66]{};
    int commit[W]{},dispatch[F]{};
    int last_commit=0,last_dispatch=0,start=0,front=0;
    int lhead=0,shead=0;
    int w=W,sq=SQ,lq=LQ;
    MDP mdp;
    deque<Pending> pending;
    array<Mem,LQ> loads{};
    array<Mem,SQ> stores{};
    bool predicted;
    explicit Machine(Mode m,int backend): mode(m),setup(backend) {
       predicted=m==IDEAL || m==PATH || m==SMB_PATH_CLEAN;
       if(backend&2){w=192;sq=48;lq=72;}
    }
    void execute(int n,const Inst& a,const History &history,int skip,int cache_time,bool changed,bool brmiss) {
       Summary &s=n<=skip?warm:stats;s.insn++;
       int dec=max({last_dispatch,dispatch[n%F]+1,commit[n%w]+1,front});
       if(a.load()) dec=max(dec,loads[lhead%lq].commit+1);
       if(a.store())dec=max(dec,stores[shead%sq].commit+1);
       dispatch[n%F]=last_dispatch=dec;
       int issue=dec+2,data=dec+1;
       for(int k=0;k<a.nin;k++) {
          if(a.store() && k>=a.addr_inputs()) data=max(data,reg[a.src[k]]);
          else issue=max(issue,reg[a.src[k]]);
       }
       int done=issue+((a.type==6||a.type==7)?3:1);
       int out=done;
       if(a.load()) {
          s.ld++;
          MDP::Pred p{};
          if(predicted) {
             while(!pending.empty() && pending.front().commit<dec) {
                auto &e=pending.front();mdp.update(e.p,e.dist,e.can);pending.pop_front();
             }
             p=mdp.read(a.pc,history);
          }
          const Mem* raw=nullptr; const Mem* guess=nullptr;
          int maxaddr=0,dist=0,all_addr=0,all_data=0,multiple=0;
          u64 required=mask(8);
          required=a.size>=64?~0ULL:((1ULL<<a.size)-1);
          for(int k=1;k<=min(shead,sq);k++) {
              const Mem* st=&stores[(shead-k)%sq];
              if(st->commit<dec)break;
              if(st->addr>issue) s.unready++;
              maxaddr=max(maxaddr,st->addr);
              if(k==p.dist)guess=st;
              if(!required || !st->overlaps(a)) continue;
              int lo=int(max(a.ea,st->ea)-a.ea);
              int hi=int(min(a.ea+a.size,st->ea+st->size)-a.ea);
              u64 covered=(~0ULL<<lo) & (hi==64?~0ULL:((1ULL<<hi)-1));
              if(!(covered&required)) continue;
              required&=~covered;
              if(!raw){raw=st;dist=k;}
              multiple++;
              all_addr=max(all_addr,st->addr); all_data=max(all_data,st->data);
          }
          bool aligned=raw && raw->ea==a.ea && raw->size>=a.size;
          if(predicted) pending.push_back({0,p,dist,aligned});
          bool hazard=all_addr>issue+1;
          int clean=guess?max(guess->addr-1,issue):issue;
          if(maxaddr>issue+1)s.unready_ld++;
          s.raw+=!!raw;s.multi+=multiple>1;
          s.partial+=raw && (required || multiple>1);
          s.live_partial+=raw && (required || multiple>1) && hazard;
          s.aligned+=aligned;s.aligned_live+=aligned && hazard;
          s.blind_hazard+=hazard;
          s.guarded+=hazard && all_addr<=clean+1;
          s.pred+=!!guess;
          s.wrong+=guess!=raw;
          s.danger+=all_addr>clean+1;
          s.false_wait+=clean>max(issue,all_addr-1);
          s.false_cycles+=max(0,clean-max(issue,all_addr-1));
          s.need_wait+=hazard;s.wait_cycles+=max(0,all_addr-1-issue);
          s.no_dep+=!raw;
          if(all_addr>clean+1) {
              int d=all_addr-clean-1;
              s.h0+=guess==nullptr;
              if(d<=1)s.h1++;else if(d<=2)s.h2++;else if(d<=4)s.h4++;else if(d<=8)s.h8++;
              else if(d<=16)s.h16++;else if(d<=32)s.h32++;else s.hbig++;
          }
          bool smb=guess && p.smb();
          bool smb_ok=smb && aligned && guess==raw;
          s.bypass+=smb;s.bypass_hit+=smb_ok;s.bypass_bad+=smb&&!smb_ok;s.bypass_dead+=p.smb()&&!guess;
          bool miss=mode==PATH?all_addr>clean+1 : mode==NO_MDP?hazard:false;
          int atu=mode==ALL_WAIT ? max(maxaddr-1,issue):mode==PATH?clean:issue;
          // All perfect-dependence modes include normal store forwarding and wait
          // for all actual byte producers. The wrong load retains verification.
          atu=max(atu,all_addr-1);
          if(miss) {atu+=8;front=max(front,atu+1);}
          done=atu+((raw && !required)?4:cache_time);
          if(raw)done=max(done,all_data+2);
          s.addr_late+=raw && all_addr>issue+1;
          s.data_late+=raw && all_data>max(issue+1,all_addr);
          s.ld_late+=issue>dec+2;
          out=done;
          if(aligned) {
             int early=max(dec+1,all_data);
             s.bypass_saved+=max(0,done-early);
             if(mode==SMB_IDEAL || mode==BOTH_IDEAL || (mode==SMB_PATH_CLEAN && smb_ok))out=min(out,early);
          }
          if(a.scalar()) {
             const Mem* prev=nullptr;
             for(int k=1;k<=min(lhead,lq);k++) {
                 auto &ld=loads[(lhead-k)%lq];
                 if(ld.commit<dec || (raw && ld.seq<raw->seq))break;
                 if(ld.equivalent(a)) {prev=&ld;break;}
             }
             if(prev) {
                bool different=prev->pc!=a.pc;
                bool same_base=a.nin==1 && prev->reg==a.src[0] && ver[a.src[0]]==prev->writer;
                s.rar++;s.rar_diffpc+=different;s.rar_chg+=changed;s.rar_base+=same_base;
                int early=max(dec+1,prev->data);
                s.rar_saved+=max(0,done-early);s.rar_better+=early<done;s.rar_slower+=early>done;
                if(mode==RAR_IDEAL || mode==BOTH_IDEAL || (mode==RAR_DIFF && different) ||
                   (mode==RAR_BASE && same_base) || (mode==RAR_CHANGED && changed) ||
                   (mode==RAR_NO_SMB && !raw) || (mode==RAR_DUP && !different)) out=min(out,early);
             }
             if(mode==VAL_IDEAL)out=dec+1;
             s.ld_available+=out<=dec+1;
          }
       } else if(a.store()) {
          s.st++;
          done=max(issue+1,data);
          out=done;
       } else if(a.branch() && brmiss && (setup&4))front=max(front,done+10);
       int retire=max({last_commit,done+1,commit[(n+w-C)%w]+1});
       commit[n%w]=last_commit=retire;
       if(a.load()||a.store()) {
          bool single=a.addr_inputs()==1;
          int r=single?a.src[0]:-1;
          Mem m{retire,issue+1,a.store()?data:out,a.pc,a.ea,a.scalar()?a.value[a.first()]:0,n,single?ver[r]:-1,r,a.size,a.scalar(),single && r==31,single};
          if(a.store())stores[shead++%sq]=m;
          else {
              loads[lhead++%lq]=m;
              if(predicted)pending.back().commit=retire;
          }
       }
       for(int k=0;k<a.nout;k++) {
          int d=a.dst[k]; if(d==65) continue;
          reg[d]=a.upd && d==a.base ? max(dec+2,reg[d])+1 : out;
          ver[d]=n;
       }
       if(n==skip)start=retire;
       s.cycles=retire-start;
    }
};
static void run(const string& id,const string& f,int skip,int end,int setup,int options) {
    Reader reader(f); Inst a; int n=0;
    Cache cache;
    History history;
    unordered_map<u64,u64> last;
    vector<unique_ptr<Machine>> machines;
    for(int i=0;i<NUM_MODES;i++)if(options&(1<<i)) machines.push_back(make_unique<Machine>(Mode(i),setup));
    array<unsigned char,1<<16> gshare{}; u64 gh=0;
    while(n<end && reader.next(a)) {
        ++n;
        require(a.size<=64,"unsupported transfer size");
        int mem=4;
        if((setup&1) && (a.load()||a.store()))mem=cache.access(a.ea,n,a.store());
        bool changed=false;
        if(a.scalar()){
            auto [it,inserted]=last.try_emplace(a.pc,a.value[a.first()]);
            changed=!inserted && it->second!=a.value[a.first()];it->second=a.value[a.first()];
        }
        bool brmiss=false;
        if(a.type==3) {
           auto &c=gshare[((a.pc>>2)^gh)&65535];brmiss=(c>=2)!=a.taken;
           c=a.taken?min(c+1,3):max(c-1,0);gh=gh*2+a.taken;
        }
        for(auto &m:machines)m->execute(n,a,history,skip,mem,changed,brmiss);
        history.process(a);
    }
    require(n==end,"window too short");
    for(auto &m:machines)m->stats.print(id,modes[m->mode],setup);
}
int main(int argc,char**argv)try{
    require(argc>=6,"usage dag SKIP END SETUP MODE_MASK id=trace.gz ...");
    Summary::header();
    for(int i=5;i<argc;i++) {
        string arg=argv[i];size_t sep=arg.find('=');require(sep!=string::npos,"need id=trace");
        run(arg.substr(0,sep),arg.substr(sep+1),stoi(argv[1]),stoi(argv[2]),stoi(argv[3]),stoi(argv[4],nullptr,0));
    }
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
