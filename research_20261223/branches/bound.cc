#define main simple_resolution_main
#include "resolution.cc"
#undef main
struct REvent{
 int id,stamp,exec,fetch,macro,cap64,cap128,cap256;
 bool bad;
};
struct Stat{
 long n=0,hit=0,join=0,read=0,wait=0,wait1=0,wait2=0;
 long r64=0,r128=0,r256=0,h128=0,rwait=0,bwait=0,delta=0,dd=0;
 void push(const REvent&e,int kind,int delay,int ref,int delivery){
    n++;hit+=kind==0;join+=kind==1;read+=kind==2;
    wait+=delay;wait1+=max(delay-1,0);wait2+=max(delay-2,0);
    r64+=e.cap64<=e.exec;r128+=e.cap128<=e.exec;r256+=e.cap256<=e.exec;
    h128+=e.cap128<=e.exec+delay;rwait+=ref-e.exec;bwait+=delivery-e.exec;
    delta+=delivery-ref;dd+=delivery>ref;
 }
 void dump(){
   for(long x:{n,hit,join,read,wait,wait1,wait2,r64,r128,r256,h128,rwait,bwait,delta,dd})printf(",%ld",x);
 }
};
int main(int argc,char**argv){
 assert(argc==4);BranchInput s(argv[1],0,2400000);
 vector<Raw> trace;
 ifstream input(argv[2],ios::binary);Raw entry{};
 while(input.read((char*)&entry,sizeof(entry)))trace.push_back(entry);
 for(int compressed:{0,1}){
   vector<REvent> events;int pos=0;
   for(auto&e:s.ctrl){
      if(e.type==COND){
        int id=events.size();auto&x=trace[id];
        assert(x.pc==e.pc&&x.macro==e.n+1&&(x.flags&1)==e.taken);
        events.push_back({id,pos,int(x.execute),int(x.fetch),int(x.macro),INT_MAX,INT_MAX,INT_MAX,bool((x.flags^(x.flags>>1))&1)});
      }
      pos+=!compressed||e.taken;
   }
   assert(events.size()==trace.size());
   int j1=0,j2=0,j3=0;
   for(auto&e:events){
      auto cutoff=[&](int&j,int q){
         while(j<int(events.size())&&events[j].stamp<e.stamp+q)j++;
         return j<int(events.size())?events[j].fetch:INT_MAX;
      };
      e.cap64=cutoff(j1,64);e.cap128=cutoff(j2,128);e.cap256=cutoff(j3,256);
   }
   sort(events.begin(),events.end(),[](auto&a,auto&b){return a.exec==b.exec?a.id<b.id:a.exec<b.exec;});
   for(int K:{1,8,16})for(int capacity:{0,2,4})for(int delay:{2,4})for(int phase:{-1,0,1,2,3}){
      if(K==1&&(capacity!=0||phase>=0||delay!=2))continue;
      Stat all{},bad{};Cache cache{capacity,delay,phase};int ref=-1,served=-1,peak=0;
      std::deque<int> queue;
      for(auto&e:events){
         auto [kind,wait]=cache.ready(e.exec,e.stamp/K);
         // One history decode output per cycle after arrival, FIFO. The
         // baseline also has one output per cycle and zero read delay.
         ref=max(e.exec,ref+1);served=max(e.exec+wait,served+1);
         while(!queue.empty()&&queue.front()<=e.exec)queue.pop_front();
         queue.push_back(served);peak=max(peak,int(queue.size()));
         if(e.macro<=400000)continue;
         all.push(e,kind,wait,ref,served);if(e.bad)bad.push(e,kind,wait,ref,served);
      }
      printf("%s,%d,%d,%d,%d,%d,%d,%d",argv[3],compressed,K,capacity,delay,phase,cache.peak,peak);
      all.dump();bad.dump();printf("\n");
   }
 }
}
