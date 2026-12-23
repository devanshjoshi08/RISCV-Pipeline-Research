// Frozen bundles. Predict whether a younger probe loses this cycle's bank.
// No issue or replay feedback in this first-pass discrimination experiment.
#include "qsample.h"
#include <unordered_map>
#include <deque>
struct Access {
   unsigned valid=0;u64 row[16]{};
   bool hit(const Access& b)const{
       auto m=valid&b.valid;
       while(m){
           int bit=__builtin_ctz(m);
           if(row[bit]!=b.row[bit])return true;
           m&=m-1;
       }
       return false;
   }
};
struct Geometry {
    int bytes,xorhash,share;
    Access index(u64 ea,int width)const {
       Access a{};
       for(u64 v=ea;v<ea+width;v=(v/bytes+1)*bytes){
          auto row=v>>6;int bank=(v/bytes)%(64/bytes);
          if(xorhash)bank^=int((row^(row>>3))%(64/bytes));
          a.valid|=1u<<bank;
          a.row[bank]=share==1?row&63:row;
       }
       return a;
    }
};
int sat(int c,bool hit){return hit?min(c+1,7):max(c-1,0);}
struct Abs {
   u64 last=0,stride=0;
   int known=0,flight=0,scores[2]{};
};
struct Feedback {
    Abs* a=nullptr;
    int when=0;
    u64 value=0;
    bool corr[2]{};
    int* victim=nullptr;
    bool lost=false;
    struct Counters {int* pair=nullptr,*gap=nullptr,*hybrid=nullptr;bool truth=false;};
    Counters edges[2]{};int ne=0;
    void commit(){
        if(a->known)a->stride=value-a->last;
        a->last=value;a->known=min(a->known+1,2);a->flight--;
        for(int i=0;i<2;i++)a->scores[i]=sat(a->scores[i],corr[i]);
        if(victim)*victim=sat(*victim,lost);
        for(int i=0;i<ne;i++){
            auto& e=edges[i];
            for(auto p:{e.pair,e.gap,e.hybrid})*p=sat(*p,e.truth);
        }
    }
};
struct Pred {
   const Op* o;
   Access actual,guess,last,stride;
   bool high=false,ever=false,correct=false,granted=false;
};
struct Result {
#define PSTATS(F) F(loads) F(eligible) F(bundle) F(dual) F(triple) F(older) F(absolute) F(absolute_high) F(absolute_high_good) F(lost) F(lost_distinct) F(hard) F(pair_hard) F(shift_tp) F(shift_fp) F(victim_tp) F(victim_fp) F(last_tp) F(last_fp) F(stride_tp) F(stride_fp) F(addr_tp) F(addr_fp) F(conf_tp) F(conf_fp) F(pair_tp) F(pair_fp) F(gap_tp) F(gap_fp) F(hyb_tp) F(hyb_fp) F(or_tp) F(or_fp) F(pair_unique_tp) F(pair_unique_fp) F(pair_same_pc) F(pair_diff_pc) F(pair_edges) F(pair_edge_losses) F(reordered) F(ld_cross)
#define DECL(k) long long k=0;
    PSTATS(DECL)
    void print(const string& id,int setup,Geometry geo,int lag,bool head=false)const {
       if(head)cout<<"trace,config,bytes,xor,share,lag";
       else cout<<id<<","<<setup<<","<<geo.bytes<<","<<geo.xorhash<<","<<geo.share<<","<<lag;
#define F(k) if(head)cout<<"," #k;else cout<<","<<k;
       PSTATS(F)
       cout<<endl;
    }
};
struct Probe {
    Geometry geo;
    int lag,skip;
    unordered_map<u64,Abs> absolute;
    unordered_map<u64,int> victim,pair,gap,hybrid;
    deque<Feedback> q;
    Result warm,z;
    Probe(Geometry g,int lag,int skip):geo(g),lag(lag),skip(skip){}
    void bundle(const Op* const group[],int count,int time){
       while(!q.empty()&&q.front().when<=time){q.front().commit();q.pop_front();}
       Pred ps[3]{};
       for(int j=0;j<count;j++){
          auto& o=*group[j];auto& p=ps[j];
          auto& s=o.n>skip?z:warm;
          s.eligible++;s.bundle+=count>=2;s.dual+=count==2;s.triple+=count==3;
          p.o=&o;p.actual=geo.index(o.ea,o.width);
          auto& a=absolute[o.pc];p.ever=!!a.known;
          p.last=geo.index(a.last,o.width);p.stride=geo.index(a.last+u64(a.flight+1)*a.stride,o.width);
          int chosen=a.scores[1]>a.scores[0];p.guess=chosen?p.stride:p.last;
          p.high=a.known==2&&a.scores[chosen]>=5;
          p.correct=p.guess.valid==p.actual.valid;
          s.absolute+=p.correct;s.absolute_high+=p.high;s.absolute_high_good+=p.high&&p.correct;
          Feedback f{};f.a=&a;f.value=o.ea;f.when=time+lag;
          f.corr[0]=p.last.valid==p.actual.valid;f.corr[1]=p.stride.valid==p.actual.valid;
          a.flight++;
          bool lost=false,hard=false,distinct=false;
          bool pl=false,psd=false,paddr=false,pconf=false,ppair=false,pgap=false,phyb=false;
          bool samepc=false;
          for(int k=0;k<j;k++){
             auto& prev=ps[k];
             bool truth=p.actual.hit(prev.actual);
             bool actual=truth&&prev.granted;
             lost|=actual;
             distinct|=actual&&o.pc!=prev.o->pc;
             hard|=actual&&!p.correct&&!prev.correct;
             bool known=p.ever&&prev.ever;
             bool predicted=known&&p.guess.hit(prev.guess);
             bool precise=p.high&&prev.high;
             pl|=known&&p.last.hit(prev.last);
             psd|=known&&p.stride.hit(prev.stride);
             paddr|=predicted;
             pconf|=predicted&&precise;
             u64 key=mix(o.pc)^prev.o->pc;
             u64 dkey=key^mix(min(o.n-prev.o->n,256));
             auto& edge=f.edges[f.ne++];
             edge={&pair[key],&gap[dkey],&hybrid[key^mix(1+int(predicted)+2*int(precise))],truth};
             ppair|=*edge.pair>=5;
             pgap|=*edge.gap>=5;
             phyb|=*edge.hybrid>=5;
             samepc|=*edge.pair>=5&&o.pc==prev.o->pc;
             s.pair_edges++;s.pair_edge_losses+=truth;
          }
          p.granted=!lost;f.lost=lost;
          if(j){
             s.older++;s.lost+=lost;s.hard+=hard;s.lost_distinct+=distinct;
             f.victim=&victim[o.pc];
             bool pv=*f.victim>=5;
             s.pair_hard+=ppair&&hard;
             s.pair_same_pc+=ppair&&lost&&samepc;s.pair_diff_pc+=ppair&&lost&&!samepc;
#define SCORE(name,test) s.name##_tp+=(test)&&lost;s.name##_fp+=(test)&&!lost;
             SCORE(shift,true)
             SCORE(victim,pv)
             SCORE(last,pl)
             SCORE(stride,psd)
             SCORE(addr,paddr)
             SCORE(conf,pconf)
             SCORE(pair,ppair)
             SCORE(gap,pgap)
             SCORE(hyb,phyb)
             SCORE(or,ppair||pconf)
             SCORE(pair_unique,ppair&&!paddr&&!pv)
          }
          q.push_back(f);
       }
    }
    void run(const vector<Op>& ops){
       const Op* group[3]{};int count=0,time=0;
       for(auto& o:ops){
          if(o.write)continue;
          auto& s=o.n>skip?z:warm;s.loads++;
          if(o.width>16 || (o.ea>>6)!=((o.ea+o.width-1)>>6)){s.ld_cross++;continue;}
          if(o.addr!=time){
             if(count)bundle(group,count,time);
             count=0;time=o.addr;
          }
          require(count<3,"need 3-load cap");
          group[count++]=&o;
       }
       if(count)bundle(group,count,time);
    }
};
int main(int argc,char**argv)try{
   require(argc>=6,"v2pairs SKIP END CONFIG LAG id=trace...");
   int skip=stoi(argv[1]),end=stoi(argv[2]),cfg=stoi(argv[3]),lag=stoi(argv[4]);
   require(cfg&8,"need three load ports");
   Result{}.print("",0,{},0,true);
   for(int i=5;i<argc;i++){
      string arg=argv[i];size_t pos=arg.find('=');
      QSample q(cfg);q.ingest(arg.substr(pos+1),end);
      for(auto geo:{Geometry{8,0,1},Geometry{8,1,1},Geometry{4,0,1},Geometry{8,0,0}}){
         Probe p(geo,lag,skip);p.run(q.ops);p.z.print(arg.substr(0,pos),cfg,geo,lag);
      }
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
