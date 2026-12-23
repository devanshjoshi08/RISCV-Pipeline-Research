// CBP25 load elimination stress screen. No claimed IPC or real predictor model.
#include "cert.h"
#include <memory>
enum Mode { RAW, BASE, LVP, CHECK, SPEC, CEILING, NMODES };
const char* labels[NMODES]={"raw","base","vp","check","spec","oracle"};
constexpr int W=512,SQ=114,LQ=192,F=6,C=8;
struct Cache {
   struct Way {u64 tag=~0ULL;int last=-1;};
   Way lines[64][12]{};
   int touch(u64 ea,int n){
      auto& set=lines[(ea>>6)%64];int victim=0;
      for(int j=0;j<12;j++){
         if(set[j].tag==(ea>>6)){set[j].last=n;return 4;}
         if(set[j].last<set[victim].last) victim=j;
      }
      set[victim]={ea>>6,n};return 12;
   }
};
struct Port {
    long long slot[4096]{};
    int capacity;
    int next(int candidate){
       if(!capacity)return candidate;
       int t=candidate;
       for(;;t++){
          auto& last=slot[t%4096];
          if((last>>8)!=t){require((last>>8)<t,"port collision");last=((long long)t<<8)+1;return t;}
          if((last&255)<capacity){last++;return t;}
       }
    }
};
struct Store{
    int commit=0,data=0,addr=0,width=0;u64 ea=0;
};
struct Totals {
   long long insns=0,cycles=0,loads=0,base=0,candidates=0,skipped=0,wrong=0,ready=0,stall=0,critical=0;
   static void header(){cout<<"trace,mode,ports,bytes,branches,insns,cycles,loads,base,candidates,skipped,wrong,ready,stall,critical\n";}
   void print(const string& trace,int mode,int ports,int bytes,int branches)const{
      cout<<trace<<","<<labels[mode]<<","<<ports<<","<<bytes<<","<<branches<<","<<insns<<","<<cycles<<","<<loads<<","<<base<<","<<candidates<<","<<skipped<<","<<wrong<<","<<ready<<","<<stall<<","<<critical<<endl;
   }
};
struct Back {
   int mode;
   Port load;
   int regs[66]{},commits[W]{},dispatch[F]{},lq[LQ]{};
   int last_commit=0,last_dispatch=0,start=0,front=0,ls=0,ss=0;
   Store sq[SQ]{};
   Totals warm,stats;
   Back(int mode,int ports):mode(mode),load{{},ports}{}
   void execute(int n,const Inst& a,int skip,int latency,bool brmiss,Decision decision) {
      auto& s=n<=skip?warm:stats;s.insns++;
      int dec=max({last_dispatch,dispatch[n%F]+1,commits[n%W]+1,front});
      if(a.load())dec=max(dec,lq[ls%LQ]+1);
      if(a.store())dec=max(dec,sq[ss%SQ].commit+1);
      dispatch[n%F]=last_dispatch=dec;
      int ready=0,data=dec+1;
      for(int j=0;j<a.nin;j++){
         if(a.store() && j>=a.addr_inputs())data=max(data,regs[a.src[j]]);
         else ready=max(ready,regs[a.src[j]]);
      }
      int issue=max(dec+2,ready);
      int out=issue+((a.type==6||a.type==7)?3:1),done=out;
      if(a.load()){
         bool base=decision==BaseHit;
         bool pc=decision==PcHit||decision==PcMiss;
         bool eligible=decision==PcHit;
         s.loads++;s.base+=base;s.candidates+=pc;s.ready+=pc && ready<=dec;
         bool pre=mode!=RAW&&base;
         bool pred=pc&&(mode==LVP||mode==SPEC||(mode==CEILING&&eligible));
         bool verified=pc && mode==CHECK;
         int check=max(ready,dec+1)+1;
         bool skip_mem=pre||((verified||mode==SPEC||mode==CEILING)&&eligible);
         if(skip_mem) {
            s.skipped++;
            done=pre?dec+1:check;
            out=verified?check:dec+1;
         } else {
            int addr=0,value=0;
            u64 needed=a.size<64?((1ULL<<a.size)-1):~0ULL;
            for(int i=1;i<=min(ss,SQ);i++){
               const auto& old=sq[(ss-i)%SQ];
               if(old.commit<dec || !needed)break;
               if(a.ea>=old.ea+old.width||old.ea>=a.ea+a.size)continue;
               int lo=int(max(a.ea,old.ea)-a.ea);
               int hi=int(min(a.ea+a.size,old.ea+old.width)-a.ea);
               u64 covered=~0ULL<<lo;
               if(hi<64)covered&=(1ULL<<hi)-1;
               if(!(covered&needed))continue;
               needed&=~covered;
               addr=max(addr,old.addr);value=max(value,old.data);
            }
            int normal=max(issue,addr-1);
            if(mode==CHECK && pc)normal=max(normal,check+1);
            int t=load.next(normal);
            s.stall+=t-normal;
            done=max(t+(needed?latency:4),value+2);
            if(pred&&!eligible){
               s.wrong++;front=max(front,(mode==SPEC?check:done)+12);
            }
            out=pred&&eligible?dec+1:done;
         }
         s.critical+=done+1>last_commit;
      } else if(a.store())out=done=max(issue+1,data);
      else if(a.branch() && brmiss)front=max(front,done+10);
      int retire=max({last_commit,done+1,commits[(n+W-C)%W]+1});
      commits[n%W]=last_commit=retire;
      if(a.store())sq[ss++%SQ]={retire,data,issue+1,a.size,a.ea};
      if(a.load())lq[ls++%LQ]=retire;
      for(int j=0;j<a.nout;j++){
         int d=a.dst[j];if(d==65)continue;
         regs[d]=a.upd && d==a.base ? max(dec+2,regs[d])+1 : out;
      }
      if(n==skip)start=retire;
      s.cycles=retire-start;
   }
};
int main(int argc,char**argv)try{
   require(argc>=7,"v2tempo SKIP END PORTS BYTES BRANCHES id=trace...");
   int skip=stoi(argv[1]),end=stoi(argv[2]),ports=stoi(argv[3]),bytes=stoi(argv[4]),branches=stoi(argv[5]);
   Totals::header();
   for(int i=6;i<argc;i++){
      string arg=argv[i];size_t cut=arg.find('=');
      Reader reader(arg.substr(cut+1));Inst a;Cache cache;
      Engine cert(true,skip,64,bytes,30);
      vector<unique_ptr<Back>> modes;
      for(int k=0;k<NMODES;k++)modes.emplace_back(make_unique<Back>(k,ports));
      array<unsigned char,1<<16> gshare{};u64 gh=0;
      for(int n=1;n<=end;n++){
         require(reader.next(a),"short CBP");require(a.size<=64,"wide memory op");
         int mem=(a.load()||a.store())?cache.touch(a.ea,n):4;
         bool miss=false;
         if(a.type==3&&branches){
           auto& c=gshare[((a.pc>>2)^gh)&65535];miss=(c>=2)!=a.taken;
           c=a.taken?min(c+1,3):max(c-1,0);gh=gh*2+a.taken;
         }
         cert.cbp(n,a);
         for(auto& m:modes)m->execute(n,a,skip,mem,miss,cert.outcome);
      }
      for(auto& m:modes)m->stats.print(arg.substr(0,cut),m->mode,ports,bytes,branches);
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
