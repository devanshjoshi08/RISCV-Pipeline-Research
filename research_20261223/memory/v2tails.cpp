// Frozen replay of fallback service and directory/slot bank pressure.
// Cost counters, no speedup or forward-progress claim.
#include "rankprog.h"
#include <map>
struct PortSweep {
   // One independent port per bank, with optional same-cycle read broadcast.
   int end[16]{},last[512]{};
   long long ops=0,bcast=0,conflict=0,wait=0,tail=0,maximum=0;
   void add(unsigned key,int t,bool fold,int banks,bool combine){
      if(combine&&last[key]==t){bcast++;return;}
      last[key]=t;
      int b=(fold?(key^(key>>3)^(key>>6)):key)&(banks-1);
      int lag=max(end[b]-t,0);
      end[b]=t+lag+1;
      ops++;conflict+=lag>0;wait+=lag;tail+=lag>3;maximum=max(maximum,(long long)lag);
   }
};
struct Side {
   QueueCost all8,prior8,prior16,prior32,age8,age16,age32,early8,early16,early32,floor8,floor16,floor32,all16,all32,full_cam,filter_cam,filter_old_cam,fanout_cam,fanout_tag,exact_cam;
   PortSweep dr8,dr8c,dr8x,dr16x,dw8,dw8x,dw16x,dcount8x,dw8xc,dcount8xc,sr8,sr16,sr8seq,sr16seq;
#define SCALARS(X) X(ld) X(st) X(frag) X(slow) X(slow_pieces) X(partial) X(overflow) X(older_hit) X(overshadow) X(diff_page) X(same_word) X(no_old) X(newer) X(upper_distance) X(prefix_distance) X(suffix_distance) X(waitrelease) X(waitrelease32) X(waitrelease128) X(would_deadlock) X(overlap) X(cmpload) X(cmpload_sensitive) X(cmpload_ideal) X(slow_narrow) X(slow_8B) X(slow_wide) X(cycles) X(chk)
#define A(k) long long k=0;
   SCALARS(A)
   void emit(const string& id,int cfg,int tail,bool header=false){
      if(header)cout<<"trace,cfg,tail";
      else cout<<id<<","<<cfg<<","<<tail;
#define B(k) if(header)cout<<"," #k;else cout<<","<<k;
      SCALARS(B)
      auto cost=[&](const char* k,QueueCost&q){
         if(header){for(auto suffix:{"slow","svc","wait","w8","w32","q4","max"})cout<<","<<k<<"_"<<suffix;}
         else cout<<","<<q.slow<<","<<q.service<<","<<q.waiting<<","<<q.wait8<<","<<q.wait32<<","<<q.over4<<","<<q.maximum;
      };
#define Q(k) cost(#k,k)
      Q(all8);Q(prior8);Q(prior16);Q(prior32);Q(age8);Q(age16);Q(age32);Q(early8);Q(early16);Q(early32);Q(floor8);Q(floor16);Q(floor32);Q(all16);Q(all32);Q(full_cam);Q(filter_cam);Q(filter_old_cam);Q(fanout_cam);Q(fanout_tag);Q(exact_cam);
      auto port=[&](const char* k,PortSweep&p){
         if(header){for(auto suffix:{"ops","bcast","conflict","wait","tail","max"})cout<<","<<k<<"_"<<suffix;}
         else cout<<","<<p.ops<<","<<p.bcast<<","<<p.conflict<<","<<p.wait<<","<<p.tail<<","<<p.maximum;
      };
#define P(k) port(#k,k)
      P(dr8);P(dr8c);P(dr8x);P(dr16x);P(dw8);P(dw8x);P(dw16x);P(dcount8x);P(dw8xc);P(dcount8xc);P(sr8);P(sr16);P(sr8seq);P(sr16seq);
      cout<<endl;
   }
};
template<unsigned N> struct Tail {
    const ByStore& prog;
    Ranks<N> dir;
    array<TaggedStore,N> sq{};
    int skip,tail;
    u64 floor=0;
    Side z;
    Tail(const ByStore& prog,int skip,int tail):prog(prog),skip(skip),tail(tail){}
    void run(const vector<Op>& ops){
       int start=0;
       deque<pair<int,unsigned>> deferred;
       auto drain=[&](int until){
          while(!deferred.empty()&&deferred.front().first<=until){
              auto [at,row]=deferred.front();
              z.sr8seq.add(row,at,false,8,true);z.sr16seq.add(row,at,false,16,true);
              deferred.pop_front();
          }
       };
       for(auto& o:ops){
          int t=o.addr;
          while(floor+1<prog.stores.size()){
             auto& s=*prog.stores[floor+1];
             if(s.retire+tail>=t)break;
             ++floor;
             require(sq[floor%N].id==floor,"release");
             sq[floor%N]={};
             if(s.n>skip)for(u64 a=s.ea;a<s.ea+s.width;a=(a/8+1)*8){
                 z.dcount8x.add(dir.bucket(a),s.retire+tail+1,true,8,false);
                 z.dcount8xc.add(dir.bucket(a),s.retire+tail+1,true,8,true);
             }
          }
          dir.release(floor);
          u64 before=prog.ord[o.n];
          if(o.write){
             require(!sq[before%N].id,"duplicate slot");
             sq[before%N]={before,o.ea,o.width};
             z.st+=o.n>skip;
             for(u64 a=o.ea;a<o.ea+o.width;a=(a/8+1)*8){
                auto k=dir.bucket(a);dir.insert(k,before);
                if(o.n<=skip)continue;
                z.dw8.add(k,t,false,8,false);z.dw8x.add(k,t,true,8,false);
                z.dw16x.add(k,t,true,16,false);z.dcount8x.add(k,t,true,8,false);
                z.dw8xc.add(k,t,true,8,true);z.dcount8xc.add(k,t,true,8,true);
             }
             continue;
          }
          if(o.n<=skip)continue;
          drain(t+1);
          z.ld++;if(!start)start=t;z.cycles=t-start+1;
          bool slow=false,need=false,oldneed=false,actual=false;
          u64 maxhi=0,maxprior=0,minlo=before;
          int probes=0;
          for(u64 lo=o.ea;lo<o.ea+o.width;lo=(lo/8+1)*8){
             z.frag++;
             const u64 hi=min(o.ea+o.width,(lo/8+1)*8);
             auto k=dir.bucket(lo);
             auto ids=dir.read(k);
             z.dr8.add(k,t,false,8,false);z.dr8c.add(k,t,false,8,true);
             z.dr8x.add(k,t,true,8,true);z.dr16x.add(k,t,true,16,true);
             need|=bool(ids[0]);
             auto res=lookup<N>(dir,sq,before,lo,hi);
             int nread=0;
             for(int j=0;j<2;j++)if(ids[j]&&ids[j]<before){
                unsigned row=ids[j]%N;
                z.sr8.add(row,t+1,false,8,true);z.sr16.add(row,t+1,false,16,true);
                if(nread++<res.probes){
                   if(nread==1){z.sr8seq.add(row,t+1,false,8,true);z.sr16seq.add(row,t+1,false,16,true);}
                   else deferred.emplace_back(t+2,row);
                }
             }
             probes+=nread;
             // Ground truth and last required tag in a backwards byte scan.
             u64 first=0,last=floor+1;
             int requested=(1u<<(hi-lo))-1;
             bool oldword=false,oldbucket=false,newer=false,youngmatch=false;
             for(u64 j=before-1;j>floor;j--){
                auto& s=sq[j%N];if(s.id!=j)continue;
                if(s.ea/8<=lo/8&&(s.ea+s.width-1)/8>=lo/8)oldword=true;
                unsigned distance=(k-dir.bucket(s.ea))&511;
                if(distance<=(s.ea%8+s.width-1)/8)oldbucket=true;
                if(!s.overlaps(lo,hi))continue;
                if(!first)first=j;
                int a=max(s.ea,lo)-lo,b=min(s.ea+s.width,hi)-lo;
                int covered=((1u<<b)-1)&~((1u<<a)-1);
                if(requested&covered){
                   requested&=~covered;
                   if(!requested)last=j;
                }
             }
             oldneed|=oldbucket;actual|=bool(first);
             if(!res.slow()){
                require(first==res.id&&(!first||last==first),"mismatch");z.chk++;
                continue;
             }
             for(auto id:ids)if(id>=before){
                newer=true;auto& s=sq[id%N];youngmatch|=s.id==id&&s.overlaps(lo,hi);
             }
             slow=true;z.slow_pieces++;
             z.partial+=res.status==Status::Partial;z.overflow+=res.status==Status::Overflow;
             z.older_hit+=!!first;z.overshadow+=youngmatch;z.newer+=newer;
             z.diff_page+=oldbucket&&!oldword;z.same_word+=oldword&&!first;z.no_old+=!oldbucket;
             // A partial cannot be supplied by an older single-store witness.
             // For partials begin at its witness to permit conventional byte merge.
             // For overflow, verified Y/P did not match, D bounds remaining candidates.
             u64 upper=before-1;
             if(res.status==Status::Overflow)upper=min(upper,ids[2]);
             else if(res.status==Status::Partial)upper=ids[res.depth-1];
             require(!first||first<=upper,"bad age bound");
             maxhi=max(maxhi,upper);minlo=min(minlo,last);
             // Equal-policy K2 count baseline. On overflow the omitted
             // candidates are strictly older than its second pointer.
             auto prior=res.status==Status::Overflow?min(before-1,ids[1]-1):upper;
             require(prior>=upper,"bad upper bound");
             maxprior=max(maxprior,prior);
             z.would_deadlock+=ids[2]>=before;
          }
          z.overlap+=actual;z.cmpload+=need;z.cmpload_sensitive+=oldneed;z.cmpload_ideal+=actual;
          if(need)z.filter_cam.probe(t,1);
          if(oldneed)z.filter_old_cam.probe(t,1);
          if(actual)z.exact_cam.probe(t,1);
          if(probes)z.fanout_tag.probe(t,(probes+1)/2);
          if(!slow)continue;
          z.slow++;z.slow_narrow+=o.width<8;z.slow_8B+=o.width==8;z.slow_wide+=o.width>8;
          int all=before-1-floor;
          int age=maxhi>=minlo?maxhi-minlo+1:0;
          z.upper_distance+=all;z.prefix_distance+=maxhi-floor;z.suffix_distance+=age;
          int stall=maxhi>floor?max(0,prog.stores[maxhi]->retire+tail+1-t):0;
          z.waitrelease+=stall;z.waitrelease32+=stall>=32;z.waitrelease128+=stall>=128;
          auto service=[&](int width)->int{
              if(!age)return 1;
              return int((maxhi-1)/width-(minlo-1)/width+1);
          };
          auto groups=[](u64 lo,u64 hi,int width){
              if(lo>hi)return 1;
              return int((hi-1)/width-(lo-1)/width+1);
          };
          z.prior8.probe(t,groups(minlo,maxprior,8));
          z.prior16.probe(t,groups(minlo,maxprior,16));
          z.prior32.probe(t,groups(minlo,maxprior,32));
          z.early8.probe(t,groups(minlo,before-1,8));
          z.early16.probe(t,groups(minlo,before-1,16));
          z.early32.probe(t,groups(minlo,before-1,32));
          z.floor8.probe(t,groups(floor+1,maxhi,8));
          z.floor16.probe(t,groups(floor+1,maxhi,16));
          z.floor32.probe(t,groups(floor+1,maxhi,32));
          z.all8.probe(t,max(1,(all+7)/8));z.all16.probe(t,max(1,(all+15)/16));
          z.all32.probe(t,max(1,(all+31)/32));
          z.age8.probe(t,service(8));z.age16.probe(t,service(16));z.age32.probe(t,service(32));
          z.full_cam.probe(t,1);z.fanout_cam.probe(t,(o.width+int(o.ea%8)+7)/8);
       }
       drain(1<<30);
    }
};
int main(int argc,char**argv)try{
   require(argc>=6,"v2tails SKIP END CONFIG TAIL id=trace ...");
   int skip=stoi(argv[1]),end=stoi(argv[2]),cfg=stoi(argv[3]),tail=stoi(argv[4]);
   Side{}.emit("",0,0,true);
   for(int i=5;i<argc;i++){
      string arg=argv[i];size_t pos=arg.find('=');
      QSample q(cfg);q.ingest(arg.substr(pos+1),end);ByStore p(q,end);
      auto run=[&]<unsigned N>(){
         Tail<N> m(p,skip,tail);m.run(q.ops);m.z.emit(arg.substr(0,pos),cfg,tail);
      };
      if(tail)run.template operator()<256>();else run.template operator()<128>();
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
