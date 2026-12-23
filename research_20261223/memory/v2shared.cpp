// Interleaved single-read SQ tag banks. Frozen earliest probe schedule with
// elastic stalls when reservations fill or stalled loads pin the SQ prefix.
// No claim of core performance. All tag slow-path requests refer to a fixed
// address-ready snapshot. Unresolved aliases still need independent LDQ replay.
#include "rankprog.h"
#include <sstream>
#include <bitset>
struct Config {
    int policy,banks,priority,cap,live;
    // Low three bits specify direct IDs; 8=use D, 16=sticky, 32=assume
    // suffix, 64=can combine all directly covered bytes plus cache.
    int group()const{return policy>=128?policy&31:0;}
    unsigned hash_mask()const{return policy&256?255:511;}
    bool ideal_early()const{return policy&512;}
    int k()const{return group()?0:policy&7;}
    bool marker()const{return policy&8;}
    bool sticky()const{return policy&16;}
    bool implicit()const{return policy&32;}
    bool merge()const{return policy&64;}
};
struct Stats {
#define METRICS(X) X(loads) X(stores) X(pieces) X(fw) X(slow) X(partial) X(direct) X(probe_rows) X(scan_rows) X(slow_cells) X(direct_cells) X(write_cells) X(write_collisions) X(split) X(direct_conflict) X(slow_conflict) X(released_cells) X(released_winner) X(first) X(last) X(stalls) X(cap_block) X(sq_block) X(pinned) X(held) X(max_held) X(peak) X(direct_latency) X(slow_latency) X(total_latency) X(excess_latency) X(late4) X(late8) X(late32) X(late128) X(max_latency) X(max_fast) X(max_slow) X(checked)
#define D(x) long long x=0;
    METRICS(D)
#define EXTRAS(X) X(retry) X(retry_direct) X(retry_slow) X(retry_block) X(retry_ports) X(retry_pending) X(retry_wait) X(retry_max) X(retry_actual)
    EXTRAS(D)
    void print(const string& trace,int cfg,int tail,const Config& c,bool head=false,bool extra=false)const{
       if(head)cout<<"trace,config,tail,policy,banks,priority,cap,live";
       else cout<<trace<<","<<cfg<<","<<tail<<","<<c.policy<<","<<c.banks<<","<<c.priority<<","<<c.cap<<","<<c.live;
#define H(x) if(head)cout<<"," #x;else cout<<","<<x;
       METRICS(H)
       if(extra){EXTRAS(H)}
       cout<<endl;
    }
};
struct Pending {
    int origin=0,before=0,pin=0,youngest=0,oldest=0,ng=0,match=0,comp=0;
    bool collect=false,slow=false,partial=false,done=false,retry=false;
    int floor0=0,oldest_pointer=0,request=0,response=0;
    int nr=0;
    int rows[256];
    unsigned live=0;
    void add(int id){
       for(int i=0;i<nr;i++)if(rows[i]==id)return;
       require(nr<256,"wide request");rows[nr++]=id;
    }
};
template<int N> struct Elastic {
    const ByStore& order;
    const Config cfg;
    const int skip,tail;
    Ranks<N> dir;
    array<TaggedStore,N> slots{};
    array<vector<int>,512> active{};
    bool overflow[512]{};
    // Partitioned no-count alternative. One extra age stripe permits
    // difference between head and tail offsets in a full queue.
    array<bitset<512>,N/2+1> bloom;
    int stripe(int id) const {return ((id-1)/cfg.group())%(N/cfg.group()+1);}
    int base=0,floor=0,clock=0,source=0,retry_issues=0;
    deque<Pending> jobs;
    Stats z;
    explicit Elastic(const ByStore&p,Config c,int s,int t):order(p),cfg(c),skip(s),tail(t){}
    void release(){
        while(base+1<int(order.stores.size())&&order.stores[base+1]->retire+tail<source)base++;
        int newfloor=base;
        for(auto& j:jobs)newfloor=min(newfloor,j.pin-1);
        require(newfloor>=floor,"head moved backward");
        if(newfloor<base&&z.first){
           z.pinned++;z.held+=base-newfloor;
           z.max_held=max(z.max_held,(long long)base-newfloor);
        }
        while(floor<newfloor){
           ++floor;auto& s=slots[floor%N];
           require(s.id==u64(floor),"release mismatch");
           for(u64 a=s.ea;a<s.ea+s.width;a=(a/8+1)*8){
               auto& b=active[dir.bucket(a)];
               require(!b.empty()&&b.back()==floor,"absent store");b.pop_back();
           }
           s={};
           if(cfg.group()&&floor%cfg.group()==0)bloom[stripe(floor)].reset();
        }
        if(cfg.policy==10)dir.release(floor);
    }
    void enter(const Op&o){
        int id=order.ord[o.n];auto& s=slots[id%N];
        require(id>floor&&id<=floor+N&&!s.id,"allocation error");
        s={u64(id),o.ea,o.width};
        for(u64 a=s.ea;a<s.ea+s.width;a=(a/8+1)*8){
            auto k=dir.bucket(a);auto& b=active[k];
            b.insert(lower_bound(b.begin(),b.end(),id,greater<int>()),id);
            overflow[k]=b.size()>=3;
            if(cfg.policy==10)dir.insert(k,id);
            if(cfg.group())bloom[stripe(id)].set(k&cfg.hash_mask());
        }
        if(o.n>skip)z.stores++;
    }
    void issue(const Op&o){
        Pending j{};
        j.collect=o.n>skip;j.origin=clock;j.before=order.ord[o.n];j.oldest=j.before;
        j.pin=cfg.live==2?floor+1:j.before;
        j.floor0=floor;j.oldest_pointer=j.before;
        bool has_match=false;
        int pieces=0;
        bitset<N/2+1> groups;
        for(u64 a=o.ea;a<o.ea+o.width;a=(a/8+1)*8){
            u64 end=min(o.ea+o.width,(a/8+1)*8);
            int k=cfg.k(),idx=dir.bucket(a);
            auto& b=active[idx];int size=int(b.size());pieces++;
            int need=(1u<<(end-a))-1,first=0;
            int direct_need=need,last=floor+1;
            bool full=false;
            for(int p=0;p<size;p++){
                int id=b[p];
                if(id>=j.before)continue;
                if(p<k){
                   j.add(id);j.oldest_pointer=min(id,j.oldest_pointer);if(cfg.live==3)j.pin=min(id,j.pin);
                }
                auto& s=slots[id%N];
                if(!s.overlaps(a,end))continue;
                int x=int(max(a,s.ea)-a),y=int(min(end,s.ea+s.width)-a);
                int mask=((1u<<y)-1)&~((1u<<x)-1);
                if(need&mask){
                   if(!first){first=id;full=s.covers(a,end);}
                   if(p<k)direct_need&=~mask;
                   j.match=j.match?min(j.match,id):id;
                   need&=~mask;
                   if(!need)last=id;
                }
            }
            if(cfg.group()){
                int g=cfg.group(),low=cfg.ideal_early()?last:floor+1;
                for(int bound=j.before-1;bound>=low;bound=((bound-1)/g)*g){
                    int stripe_id=stripe(bound);
                    if(bloom[stripe_id].test(idx&cfg.hash_mask()))groups.set(stripe_id);
                }
                if(first)require(groups.test(stripe(first)),"partition missed store");
                has_match|=!!first;
                if(j.collect)z.checked++;
                continue;
            }
            bool unseen=size>k;
            if(cfg.implicit()||cfg.sticky()){
               require(k==2,"sticky for two");
               unseen=size>=2&&b[1]>floor+1&&(cfg.implicit()||overflow[idx]);
            }
            if(cfg.live==3&&unseen)j.pin=floor+1;
            bool partial=first&&!full;
            bool direct=first&&first>=(size>=k?b[k-1]:0)&&full;
            bool slow=cfg.merge()?unseen&&direct_need!=0:(!direct&&(unseen||first));
            if(cfg.policy==10){
                auto answer=lookup<N>(dir,slots,j.before,a,end);
                require(answer.slow()==slow,"rank disagrees");
                if(!slow)require(answer.id==u64(first),"wrong fast");
                if(j.collect)z.checked++;
            }
            has_match|=!!first;
            if(!slow)continue;
            int upper=j.before-1;
            bool direct_overlap=first&&first>=(size>=k?b[k-1]:0);
            if(direct_overlap&&!cfg.merge())upper=first;
            else {
               require(size>=k,"no upper");
               upper=min(upper,cfg.marker()?b[k]:b[k-1]-1);
            }
            if(!cfg.merge())require(!first||first<=upper,"missed forward");
            if(upper<last){
               require(upper==floor&&last==floor+1&&!first,"inconsistent interval");
               continue; // no older SQ store exists for this fragment
            }
            j.slow=true;j.partial|=partial;
            j.youngest=max(j.youngest,upper);j.oldest=min(j.oldest,last);
        }
        if(cfg.group()&&groups.any()){
           for(int id=j.before-1;id>floor;--id){
              if(!groups.test(stripe(id))||slots[id%N].id!=u64(id))continue;
              require(j.nr<256,"too many rows");j.rows[j.nr++]=id;
              j.oldest_pointer=id;
              if(cfg.live==3)j.pin=min(id,j.pin);
           }
        }
        if(j.collect){
           if(!z.first)z.first=source;
           z.last=source;z.loads++;z.pieces+=pieces;z.split+=pieces>1;
           z.fw+=has_match;z.direct+=!!j.nr;z.probe_rows+=j.nr;z.slow+=j.slow;z.partial+=j.partial;
        }
        if(j.slow){
           require(j.youngest>=j.oldest,"empty slow range");
           j.ng=(j.youngest-1)/8;
           if(j.collect)z.scan_rows+=j.ng-(j.oldest-1)/8+1;
        }
        if(j.nr||j.slow)jobs.push_back(j);
    }
    void finish(Pending& j){
        if(cfg.live>=4&&!j.retry){
            // Conservative implementable trigger. Never use whether the true
            // producer drained to decide if a new cache read is necessary.
            bool stale=j.oldest_pointer<=floor;
            bool slow=j.slow&&(floor>j.floor0||cfg.live==5);
            if(stale||slow){
                j.retry=true;j.request=clock+1;
                if(j.collect){
                    z.retry++;z.retry_direct+=!j.slow;z.retry_slow+=j.slow;
                    z.retry_actual+=j.match&&j.match<=floor;
                }
                return;
            }
            require(!j.match||j.match>floor,"uncovered released source");
        }
        j.done=true;
        if(cfg.live==2||cfg.live==3)require(!j.match||j.match>floor,"released protected store");
        if(!j.collect)return;
        int delay=clock-j.origin;
        z.total_latency+=delay;z.excess_latency+=max(0,delay-1);
        z.max_latency=max(z.max_latency,(long long)delay);
        z.late4+=delay>4;z.late8+=delay>8;z.late32+=delay>32;z.late128+=delay>128;
        z.released_winner+=j.match&&j.match<=floor;
        if(j.slow){z.slow_latency+=delay;z.max_slow=max(z.max_slow,(long long)delay);}
        else {z.direct_latency+=delay;z.max_fast=max(z.max_fast,(long long)delay);}
    }
    void serve(int offered=0){
        retry_issues=0;
        if(jobs.empty())return;
        if(cfg.live>=4){
            for(auto& j:jobs)if(j.retry){
                if(j.response){
                    if(clock>=j.response)finish(j);
                }else if(clock>=j.request){
                    bool defer=(cfg.live==6||cfg.live==7)&&offered+retry_issues>=3&&clock-j.request<4;
                    if(retry_issues<3&&!defer){
                       retry_issues++;
                       j.response=clock+(cfg.live==7?12:4);
                       if(j.collect){
                          z.retry_ports++;z.retry_wait+=clock-j.request;
                          z.retry_max=max(z.retry_max,(long long)(clock-j.request));
                       }
                    }else if(j.collect)z.retry_pending++;
                }
            }
        }
        int taken[16]{};
        auto read=[&](int id,bool slow,bool record){
           if(id<=floor){
              if(record)z.released_cells++;
              if(cfg.live)return true;
           }
           int& slot=taken[(id-1)&(cfg.banks-1)];
           if(slot==id)return true; // same-row broadcast
           if(slot) {
              if(record){z.direct_conflict+=!slow;z.slow_conflict+=slow;}
              return false;
           }
           slot=id;
           if(record){z.slow_cells+=slow;z.direct_cells+=!slow;}
           return true;
        };
        Pending* fallback=nullptr;
        for(auto& j:jobs)if(!j.nr&&j.slow&&!j.retry){fallback=&j;break;}
        auto scan=[&](){
           if(!fallback)return;
           auto& j=*fallback;
           int group=j.ng*8;
           if(!j.live)for(int p=1;p<=8;p++)if(group+p>=j.oldest&&group+p<=j.youngest)j.live|=1u<<(p-1);
           for(int p=1;p<=8;p++){
              unsigned bit=1u<<(p-1);
              if((j.live&bit)&&read(group+p,true,j.collect))j.live^=bit;
           }
           if(!j.live){
              if(j.ng*8<j.oldest||(cfg.live&&j.ng*8<=floor))finish(j);
              else --j.ng;
           }
        };
        bool prior=cfg.priority==1||(cfg.priority==2&&fallback&&clock-fallback->origin>=4)
                     ||(cfg.priority==3&&fallback&&clock-fallback->origin>=4&&(clock&1));
        if(prior)scan();
        auto directs=[&](bool protected_only){
        for(auto& j:jobs)if(j.nr){
           if(cfg.priority==4&&((clock-j.origin>=3)!=protected_only))continue;
           int kept=0;
           for(int p=0;p<j.nr;p++)if(!read(j.rows[p],false,j.collect))j.rows[kept++]=j.rows[p];
           j.nr=kept;
           if(!kept&&!j.slow)finish(j);
        }
        };
        if(cfg.priority==4){directs(true);scan();directs(false);}
        else {directs(false);if(!prior)scan();}
        jobs.erase(remove_if(jobs.begin(),jobs.end(),[](auto& j){return j.done;}),jobs.end());
    }
    void run(const vector<Op>& ops){
       for(size_t i=0;i<ops.size();){
          int q=ops[i].addr;
          size_t end=i;int maxid=0,loads=0;
          while(end<ops.size()&&ops[end].addr==q){
             auto& o=ops[end++];loads+=!o.write;
             maxid=max(maxid,int(order.ord[o.n])-!o.write);
          }
          while(source<q){
             if(jobs.empty()){clock+=q-source;source=q;break;}
             release();serve();source++;clock++;
          }
          for(;;){
             release();serve(loads);
             bool port=retry_issues+loads>3;
             bool sq=maxid>floor+N,cap=int(jobs.size())+loads>cfg.cap;
             if(!sq&&!cap&&!port)break;
             require(loads<=cfg.cap,"wide bundle");require(maxid<=base+N,"baseline span");
             if(z.first){z.stalls++;z.sq_block+=sq;z.cap_block+=cap;z.retry_block+=port;}
             clock++;require(clock-source<20000000,"block timeout");
          }
          int writes=0;
          for(;i<end;i++){
             auto& o=ops[i];
             if(o.write){
                unsigned bit=1u<<((order.ord[o.n]-1)&(cfg.banks-1));
                if(o.n>skip){z.write_cells++;z.write_collisions+=!!(writes&bit);}
                writes|=bit;enter(o);
             } else issue(o);
          }
          if(z.first)z.peak=max(z.peak,(long long)jobs.size());
          source++;clock++;
       }
       while(!jobs.empty()){release();serve();source++;clock++;}
    }
};
int main(int argc,char**argv)try{
   require(argc>=7,"v2shared SKIP END CONFIG TAIL policies id=trace ...");
   int skip=stoi(argv[1]),end=stoi(argv[2]),cfg=stoi(argv[3]),tail=stoi(argv[4]);
   vector<Config> modes;
   string part;istringstream in(argv[5]);
   while(getline(in,part,',')){
      Config c{};
      require(sscanf(part.c_str(),"%d/%d/%d/%d/%d",&c.policy,&c.banks,&c.priority,&c.cap,&c.live)==5,"policy format");
      require((c.banks==8||c.banks==16)&&((c.k()>=1&&c.k()<=4)||c.group()==2||c.group()==4||c.group()==8),"invalid policy");
      require((cfg&8)||c.live<4,"retry assumes three load ports");
      modes.push_back(c);
   }
   bool extra=any_of(modes.begin(),modes.end(),[](auto& c){return c.live>=4;});
   Stats{}.print("",0,0,{},true,extra);
   for(int i=6;i<argc;i++){
      string arg=argv[i];size_t pos=arg.find('=');
      QSample q(cfg);q.ingest(arg.substr(pos+1),end);ByStore p(q,end);
      for(auto c:modes){
         auto run=[&]<int N>(){
             Elastic<N> e(p,c,skip,tail);e.run(q.ops);e.z.print(arg.substr(0,pos),cfg,tail,c,false,extra);
         };
         if(tail)run.template operator()<256>();else run.template operator()<128>();
      }
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
