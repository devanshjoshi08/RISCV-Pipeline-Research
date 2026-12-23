#include "rankprog.h"
struct Measured {
#define RANKFIELDS(X) X(loads) X(stores) X(pieces) X(st_pieces) X(ghost_pieces) X(active_max) X(first) X(last) X(disabled) X(pending) X(late_alias) X(any_alias) X(ready_alias) X(ready_full) X(ready_partial) X(any_bucket) X(any_older_bucket) X(no_filter_cmps) X(perfect_filter_cmps) X(bloom_cmps) X(age_bloom_cmps) X(ideal_cam_active) X(strict1) X(count1) X(count2) X(count3) X(count4) X(ranked) X(third) X(revive8) X(revive11) X(fwd) X(empty) X(probes) X(probes_parallel) X(need2) X(need3) X(extra3) X(slow_partial) X(slow_overflow) X(slow_uncertain) X(actual_slow) X(touched_ld) X(two_ld) X(three_ld) X(revive8_ld) X(revive11_ld) X(c1_ld) X(c2_ld) X(c3_ld) X(c4_ld) X(checks)
#define D(x) long long x=0;
    RANKFIELDS(D)
    QueueCost q1,q2,q3,q4,q8,q16,qcount2;
    Banks rank_w,count_w,look_r;
    static void header(){
       cout<<"trace,setup,tail,ghost,slots";
#define H(x) cout<<"," #x;
       RANKFIELDS(H)
       for(const char* key:{"q1","q2","q3","q4","q8","q16","qcount2"})
          for(const char* f:{"slow","service","waiting","wait8","wait32","over4","maximum"})cout<<","<<key<<"_"<<f;
       for(const char* key:{"rank_w","count_w","look_r"})
          for(const char* f:{"ops","conflicts","wait","maxwait"})cout<<","<<key<<"_"<<f;
       cout<<"\n";
    }
    void emit(string id,int setup,int tail,int ghost,int slots)const{
       cout<<id<<","<<setup<<","<<tail<<","<<ghost<<","<<slots;
#define P(x) cout<<","<<x;
       RANKFIELDS(P)
       for(auto* q:{&q1,&q2,&q3,&q4,&q8,&q16,&qcount2})
          cout<<","<<q->slow<<","<<q->service<<","<<q->waiting<<","<<q->wait8<<","<<q->wait32<<","<<q->over4<<","<<q->maximum;
       for(auto* b:{&rank_w,&count_w,&look_r})
          cout<<","<<b->ops<<","<<b->conflicts<<","<<b->wait<<","<<b->maxwait;
       cout<<endl;
    }
};
template<unsigned N> struct Monitor {
   const ByStore& prog;
   Ranks<N> dir;
   Ranks<N,1,false> rev8;
   Ranks<N,4,false> rev11;
   array<TaggedStore,N> sq{};
   array<vector<u64>,512> outstanding;
   Measured z;
   int skip,tail,ghost,drop;
   unsigned mi=0;
   u64 floor=0;
   explicit Monitor(const ByStore& p,int skip,int tail,int ghost,int drop):prog(p),skip(skip),tail(tail),ghost(ghost),drop(drop){}
   void release(int t) {
       while(floor+1<prog.stores.size()){
          const auto& s=*prog.stores[floor+1];
          if(s.retire+tail>=t)break;
          floor++;
          require(sq[floor%N].id==floor,"release before address match");
          sq[floor%N]={};
          for(u64 ea=s.ea;ea<s.ea+s.width;ea=(ea/8+1)*8){
             auto k=dir.bucket(ea);auto& b=outstanding[k];
             require(!b.empty()&&b.back()==floor,"retired live index");
             b.pop_back();
             if(s.n>skip)z.count_w.add(k,s.retire+tail+1);
          }
       }
       dir.release(floor);rev8.release(floor);rev11.release(floor);
   }
   void update(unsigned k,u64 id,int t,bool collect,bool killed) {
       if(collect){
          if(killed)z.ghost_pieces++;else z.st_pieces++;
          z.rank_w.add(k,t);z.count_w.add(k,t);
       }
       if(drop>0&&(mix(id*65537+k)%drop)==0){
          if(collect)z.disabled++;
          dir.skip(k,id);rev8.skip(k,id);rev11.skip(k,id);
       } else {dir.insert(k,id);rev8.insert(k,id);rev11.insert(k,id);}
   }
   void inject(const Op& miss) {
       release(miss.addr);
       u64 next=prog.ord[miss.n];
       // Killed wrong-path identities reuse subsequent logical slot IDs.
       // Only the directory sees them. Probe state never exposes killed data.
       // Positive ghost = adversarial recent addresses, negative = uniform.
       for(int i=0;i<abs(ghost);i++){
          u64 id=next+i;
          if(id>floor+N||id<=floor)continue;
          unsigned k=unsigned(mix((u64(miss.n)<<8)+i)&511);
          if(ghost>0&&int(next)>i+1)k=dir.bucket(prog.stores[next-i-1]->ea);
          update(k,id,miss.addr,miss.n>skip,true);
          if(miss.n>skip)z.count_w.add(k,miss.addr+1);
       }
   }
   void run(const vector<Op>& ops) {
      for(auto& o:ops){
         if(ghost)while(mi<prog.miss.size()&&prog.miss[mi].addr<=o.addr)inject(prog.miss[mi++]);
         release(o.addr);
         bool collect=o.n>skip;
         u64 before=prog.ord[o.n];
         if(o.write){
            require(before>floor&&before<=floor+N,"insufficient SQ span");
            if(collect)z.stores++;
            require(!sq[before%N].id,"duplicate live SQ slot");
            sq[before%N]={before,o.ea,o.width};
            for(u64 ea=o.ea;ea<o.ea+o.width;ea=(ea/8+1)*8){
               auto k=dir.bucket(ea);auto& b=outstanding[k];
               b.insert(lower_bound(b.begin(),b.end(),before,greater<u64>()),before);
               update(k,before,o.addr,collect,false);
            }
            continue;
         }
         if(!collect)continue;
         require(before>floor,"load older than released floor");
         z.loads++;if(!z.first)z.first=o.addr;
         z.last=o.addr;
         int length=int(before-floor-1);
         z.active_max=max(z.active_max,(long long)length);
         bool slow=false,third=false,r8=false,r11=false,c1=false,c2=false,c3=false,c4=false,touched=false;
         for(u64 a=o.ea;a<o.ea+o.width;a=(a/8+1)*8){
            z.pieces++;
            u64 end=min(o.ea+o.width,(a/8+1)*8);
            unsigned k=dir.bucket(a);
            z.look_r.add(k,o.addr);
            // Independent older-store scan including any unresolved older alias.
            u64 first=0,known=0;
            int ready=0;
            bool pending=false,covers=false;
            for(u64 j=before-1;j>floor;j--){
               auto& s=*prog.stores[j];
               if(s.addr<=o.addr)ready++;else pending=true;
               if(s.ea>=end||s.ea+s.width<=a)continue;
               if(!first)first=j;
               if(!known&&s.addr<=o.addr){known=j;covers=s.ea<=a&&s.ea+s.width>=end;}
            }
            z.pending+=pending;z.late_alias+=first!=known;
            z.any_alias+=!!first;z.ready_alias+=!!known;
            z.ready_full+=covers;z.ready_partial+=known&&!covers;
            z.no_filter_cmps+=N;z.perfect_filter_cmps+=known?N:0;
            z.ideal_cam_active+=ready;
            auto& list=outstanding[k];
            unsigned pos=0,older=0;u64 banks=0,oldbanks=0;
            for(size_t j=0;j<list.size();j++){
               auto id=list[j];
               if(id==known)pos=j+1;
               banks|=1ULL<<((id%N)/8);
               if(id<before){older++;oldbanks|=1ULL<<((id%N)/8);}
            }
            require(bool(known)==bool(pos),"live index lost alias");
            z.any_bucket+=!list.empty();z.any_older_bucket+=!!older;
            z.bloom_cmps+=8*popcount(banks);z.age_bloom_cmps+=8*popcount(oldbanks);
            auto fail=[&](unsigned limit){return (!covers||pos>limit)&&(list.size()>limit||known);};
            z.strict1+=!list.empty()&&(!covers||pos!=1);
            z.count1+=fail(1);z.count2+=fail(2);z.count3+=fail(3);z.count4+=fail(4);
            c1|=fail(1);c2|=fail(2);c3|=fail(3);c4|=fail(4);touched|=!list.empty();
            auto action=lookup<N>(dir,sq,before,a,end);
            auto plus=lookup<N>(dir,sq,before,a,end,true);
            auto slim=lookup<N>(rev8,sq,before,a,end);
            auto wide=lookup<N>(rev11,sq,before,a,end);
            for(auto answer:{action,plus,slim,wide})if(!answer.slow()){
               z.checks++;require(answer.id==known&&(!known||covers),"unsafe fast lookup");
            }
            if(!ghost&&!drop)require(action.slow()==fail(2),"clean two-id count mismatch");
            auto ids=dir.read(k);
            z.probes_parallel+=(ids[0]&&ids[0]<before)+(ids[1]&&ids[1]<before);
            z.ranked+=action.slow();z.third+=plus.slow();z.revive8+=slim.slow();z.revive11+=wide.slow();
            z.fwd+=action.status==Status::Forward;z.empty+=action.status==Status::Empty;
            z.probes+=action.probes;z.need2+=action.probes>1;z.need3+=plus.probes>2;
            z.extra3+=plus.probes>action.probes;
            z.slow_partial+=action.status==Status::Partial;
            z.slow_overflow+=action.status==Status::Overflow;
            z.slow_uncertain+=action.status==Status::Untracked;
            z.actual_slow+=action.slow()&&known;
            slow|=action.slow();third|=plus.slow();r8|=slim.slow();r11|=wide.slow();
         }
         z.touched_ld+=touched;z.two_ld+=slow;z.three_ld+=third;z.revive8_ld+=r8;z.revive11_ld+=r11;
         z.c1_ld+=c1;z.c2_ld+=c2;z.c3_ld+=c3;z.c4_ld+=c4;
         // One fallback pipeline, all older SQ tags touched in fixed-size groups.
         int c8=max(1,(length+7)/8);
         if(slow){
            z.q4.probe(o.addr,max(1,(length+3)/4));
            z.q8.probe(o.addr,c8);
            z.q16.probe(o.addr,max(1,(length+15)/16));
         }
         if(c1)z.q1.probe(o.addr,c8);
         if(c2)z.qcount2.probe(o.addr,c8);
         if(third)z.q3.probe(o.addr,c8);
         if(r11)z.q2.probe(o.addr,c8);
      }
   }
};
int main(int argc,char**argv)try{
   require(argc>=7,"v2ranks SKIP END SETUP TAIL GHOST id=trace...");
   int skip=stoi(argv[1]),end=stoi(argv[2]),cfg=stoi(argv[3]),tail=stoi(argv[4]),ghost=stoi(argv[5]);
   int drop=getenv("QDROP")?atoi(getenv("QDROP")):0;
   Measured::header();
   for(int i=6;i<argc;i++){
      string arg=argv[i];size_t pos=arg.find('=');
      QSample q(cfg);q.ingest(arg.substr(pos+1),end);ByStore p(q,end);
      auto run=[&]<unsigned N>(){
         Monitor<N> m(p,skip,tail,ghost,drop);
         m.run(q.ops);m.z.emit(arg.substr(0,pos),cfg,tail,ghost,N);
      };
      if(tail)run.template operator()<256>();else run.template operator()<128>();
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
