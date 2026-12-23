#include "branch_io.h"
#include "seznec_cbp2025.h"
#include <sys/wait.h>
#include <unistd.h>
static CBP2025 ng;
struct Raw {u64 pc;unsigned fetch,execute,macro,flags;};
static_assert(sizeof(Raw)==24);
void trial(const BranchInput&stream,const vector<int>&lag,const char*name,int style,int width,int mode){
    tickets::mode=mode;
    using Q=pair<long,int>;
    set<Q> arrivals;set<int> outstanding;
    vector<int> pred(stream.ctrl.size());
    long now=0,last=-1,ordered=0;
    u64 checksum=0;
    long count=0,miss=0,ooo=0,occupancy=0,ready=0,full=0,redirect=0;
    int maxpending=0;
    auto drain=[&](long t){
        while(!arrivals.empty()&&arrivals.begin()->first<=t){
            auto [stamp,i]=*arrivals.begin();arrivals.erase(arrivals.begin());
            auto&e=stream.ctrl[i];
            bool roi=e.n>=400000;
            ooo+=roi&&i!=*outstanding.begin();
            assert(outstanding.erase(i));
            tickets::begin(i,pred[i]!=e.taken,roi);
            ng.update(i+1,0,e.pc,e.taken,pred[i],e.target);
            tickets::finish();
            ready+=roi&&tickets::fast;
        }
    };
    for(int i=0;i<int(stream.ctrl.size());i++){
        auto&e=stream.ctrl[i];bool roi=e.n>=400000;
        drain(now);
        while(!outstanding.empty()&&*outstanding.begin()+width<=i){
           assert(!arrivals.empty());long t=arrivals.begin()->first;
           if(roi)full+=t-now;
           drain(now=t);
        }
        if(e.type!=COND){
           ng.TrackOtherInst(e.pc,(e.type==IJMP||e.type==ICALL||e.type==RET)?2:0,true,e.target);
        }else{
           int p=ng.predict(i+1,0,e.pc);pred[i]=p;
           tickets::capture(i);
           ng.history_update(i+1,0,e.pc,1,e.taken,e.target);
           long finish=now+max(lag[i],1);
           if(style==2)finish=now+64;
           long arrival=style==1?finish:max(finish,ordered+1);
           ordered=max(ordered,arrival);
           assert(arrivals.emplace(arrival,i).second&&outstanding.insert(i).second);
           checksum=scramble(checksum^(u64(e.n)<<1)^p);
           if(roi){
              count++;miss+=e.taken!=p;
              maxpending=max(maxpending,int(outstanding.size()));
              occupancy+=outstanding.size();
           }
           // Stop correct-path fetch until an NG miss resolves, allowing
           // older unretired callbacks. No wrong-path labels or traffic.
           if(e.taken!=p){
               if(roi)redirect+=finish-now-1;
               now=finish-1;
           }
        }
        now++;
    }
    drain(LONG_MAX);
    assert(tickets::q.empty()&&tickets::study::active.empty()&&outstanding.empty()&&ng.pred_time_histories.empty());
    printf("%s,%d,%d,%d,%ld,%ld,%ld,%ld,%d,%ld,%ld,%lx,%lx",name,style,width,mode,count,miss,ooo,occupancy,maxpending,full,redirect,(unsigned long)checksum,tickets::final_digest());
    using namespace tickets;
    for(auto p:{replayed,stale,ambiguous,late,overlap,tagwrites})printf(",%lu",p);
    study::dump();printf("\n");fflush(stdout);
}
int main(int argc,char**argv){
 assert(argc==4);BranchInput stream(argv[1],0,2400000);ifstream input(argv[2],ios::binary);Raw a{};
 vector<int>lag;
 for(auto&e:stream.ctrl){
    if(e.type==COND){
      assert(input.read((char*)&a,sizeof(a)));
      assert(e.pc==a.pc&&e.n+1==a.macro&&(a.flags&1)==e.taken&&a.fetch<=a.execute);
      lag.push_back(a.execute-a.fetch);
    }else lag.push_back(0);
 }
 assert(input.peek()==EOF);
 for(int style:{0,1,2})for(int width:{64,128}){
   if(style==2&&width==64)continue;
   for(int mode:{0,1,2}){
     auto pid=fork();assert(pid>=0);
     if(!pid){trial(stream,lag,argv[3],style,width,mode);_exit(0);}
     int status=0;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&!WEXITSTATUS(status));
   }
 }
}
