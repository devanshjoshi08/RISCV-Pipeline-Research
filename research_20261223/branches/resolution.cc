#include "branch_io.h"
// Fixed emitted conditional execution order. The model replays only known
// correct-path resolutions and measures the queue serving earlier history
// frames. Current-group corrected symbols are an additional side input.
struct Raw{u64 pc;unsigned fetch,execute,macro,flags;};
static_assert(sizeof(Raw)==24);
struct Event{
 int uid,t,fetch,id,macro;bool wrong;
 bool roi()const{return macro>400000;}
};
struct Cache{
 int cap,lat,phase;
 vector<int> lines;
 unordered_map<int,int> pending;deque<pair<int,int>>q;
 int next=0,peak=0;
 bool reserved(int time)const{return phase>=0&&time%4==phase;}
 bool touch(int group,bool add){
    if(!cap)return false;
    int i=0;while(i<int(lines.size())&&lines[i]!=group)i++;
    bool found=i<int(lines.size());
    if(!found&&!add)return false;
    if(found)lines.erase(lines.begin()+i);
    lines.insert(lines.begin(),group);
    if(int(lines.size())>cap)lines.pop_back();
    return found;
 }
 // 0 resident, 1 concurrent or queued access, 2 independent read.
 pair<int,int> ready(int time,int group){
    while(!q.empty()&&q.front().first<=time){
       auto [when,key]=q.front();q.pop_front();
       assert(pending.erase(key));touch(key,true);
    }
    if(touch(group,false))return {0,0};
    if(auto it=pending.find(group);it!=pending.end())return {1,it->second-time};
    int slot=max(time,next);
    if(reserved(slot))slot++;
    next=slot+1;
    pending[group]=slot+lat;q.emplace_back(slot+lat,group);
    peak=max(peak,int(q.size()));
    return {2,slot+lat-time};
 }
};
struct Count{
 long n=0,resident=0,merge=0,fresh=0,sum=0,prior=0,head=0;
 vector<int> delays;
 void add(int kind,int wait,bool ordered,bool ready){
   n++;resident+=kind==0;merge+=kind==1;fresh+=kind==2;
   sum+=wait;prior+=ordered;head+=ready;delays.push_back(wait);
 }
 void dump(){
   sort(delays.begin(),delays.end());auto at=[&](int p){return delays.empty()?0:delays[(delays.size()-1)*p/100];};
   long one=0,two=0;
   for(int x:delays){one+=max(0,x-1);two+=max(0,x-2);}
   printf(",%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%d,%d,%d,%d",n,resident,merge,fresh,sum,one,two,prior,head,at(50),at(95),at(99),at(100));
 }
};
int main(int argc,char**argv){
 assert(argc==4);
 BranchInput stream(argv[1],0,2400000);
 ifstream input(argv[2],ios::binary);
 vector<Event> v;vector<int> prior,train;
 int pos=0,mature=-1,slot=-1,lastFetch=0,reorders=0;
 for(auto&e:stream.ctrl){
    if(e.type==COND){
       Raw d{};assert(input.read((char*)&d,sizeof(d)));
       assert(d.pc==e.pc&&e.n+1==d.macro&&bool(d.flags&1)==e.taken&&d.execute>=d.fetch);
       bool w=(d.flags^(d.flags>>1))&1;
       assert(d.fetch>=lastFetch);lastFetch=d.fetch;
       v.push_back({int(v.size()),int(d.execute),int(d.fetch),pos,int(d.macro),w});
       prior.push_back(mature);train.push_back(slot);
       mature=max(mature,int(d.execute));slot=max(slot+1,mature);
    }
    pos++;
 }
 assert(input.peek()==EOF);
 sort(v.begin(),v.end(),[](auto&a,auto&b){return a.t==b.t?a.uid<b.uid:a.t<b.t;});
 int frontier=-1,begin=INT_MAX,last=0,oo=0,width=0,peak=0,prev=-1;
 for(auto&e:v){
   if(e.roi()){
      begin=min(begin,e.t);last=max(last,e.t);oo+=e.uid<frontier;
      if(e.t!=prev)width=0;prev=e.t;peak=max(peak,++width);
   }
   frontier=max(frontier,e.uid);
 }
 for(int K:{8,16})for(int capacity:{0,1,2,4,8})for(int delay:{2,4})for(int phase:{-1,0,1,2,3}){
   Count all{},bad{};Cache cache{capacity,delay,phase};
   for(auto&e:v){
      auto [kind,wait]=cache.ready(e.t,e.id/K);
      if(!e.roi())continue;
      bool ordered=prior[e.uid]<e.t,ready=train[e.uid]<e.t;
      all.add(kind,wait,ordered,ready);if(e.wrong)bad.add(kind,wait,ordered,ready);
   }
   printf("%s,%d,%d,%d,%d,%d,%d,%d,%d",argv[3],K,capacity,delay,phase,last-begin+1,oo,peak,cache.peak);
   all.dump();bad.dump();printf("\n");
 }
}
