#pragma once
// Frozen prediction audit. Every slot is enumerated from the prior BTB
// before the first control of the packet, including unreachable suffixes.
// Observable events alone train score -> hazard calibration at FIFO feedback.
namespace haz {
enum Rule{REF,CAL,TH40,MAP,PCAL,PMAP,MERGE,PMERGE,EARLY,LATE,COUNT};
struct Bin{
 int n=0,t=0;
 void learn(bool y){n++;t+=y;if(n>=2048){n>>=1;t>>=1;}}
 double estimate(double p,int strength=16)const{return (t+p*strength)/(n+strength);}
};
struct Point{int id,k,p;};struct Edge{u64 pc=0,next=0;bool cond=false;};
struct Slot{
 Edge a;int k,p;bool pred[COUNT]{};double h,hp;
};
struct Stat{
 long long duplicate=0,blocks=0,control=0,bad=0,hidden=0,issued=0,used=0,disagree=0;
 long long dir[COUNT]{},path[COUNT]{},extra[COUNT]{},stop[COUNT]{},masked[COUNT]{},addr[COUNT]{},same[COUNT]{};
 void dump(const char*name,int mode,int slots){
   for(int j=0;j<COUNT;j++)fprintf(stderr,"\nHAZ,%s,%d,%d,%d,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld\n",name,mode,slots,j,duplicate,blocks,control,bad,hidden,issued,used,disagree,dir[j],path[j],extra[j],stop[j],masked[j],addr[j],same[j]);
 }
};
struct Block{
 vector<array<Edge,4>> btb;
 int sh=0,begin=0,packet=-1;
 u64 nextpc=0,boundary=0;
 Slot s[32];int n=0,reached=0;
 Point pending[512]{};
 Bin all[512],pos[2048];
 bool roi=false,broken=false,missed=false,taken=false,duplicate=false;
 u64 endpoint=0,outcome=0;
 int errors[COUNT]{},global=0,flips=0;
 Stat stats[5];
 void init(int size,int shift,int start){btb.resize(size/4);sh=shift;begin=start;}
 auto& set(u64 pc){return btb[scramble(u64(int64_t(pc)>>sh))&(btb.size()-1)];}
 void update(const Branch&e){
   if(!e.hit)return;
   auto&p=pending[e.id&511];assert(p.id==e.id);
   if(p.k>=0){all[p.k].learn(e.tk);pos[p.p].learn(e.tk);}
 }
 void close(){
   if(packet<0||!roi)return;
   if(!taken&&(reached!=n||endpoint))broken=true;
   auto&x=stats[min(n,4)];x.blocks++;x.bad+=broken;
   if(broken)return;
   x.duplicate+=duplicate;x.issued+=n;x.used+=reached;x.hidden+=missed;x.control+=global;x.disagree+=flips;
   for(int j=0;j<COUNT;j++){
      int pos=0;while(pos<n&&!s[pos].pred[j])pos++;
      u64 target=pos<n?s[pos].a.next:boundary;
      bool wrong=missed||errors[j];
      x.path[j]+=wrong;x.dir[j]+=errors[j];
      x.extra[j]+=errors[j]+missed-wrong;
      x.addr[j]+=target!=outcome;
      x.same[j]+=wrong&&target==outcome;
      x.stop[j]+=pos<n;
      x.masked[j]+=pos+1<reached;
   }
 }
 void open(const Branch&e){
   close();roi=e.n>=begin;packet=e.packet;
   n=reached=global=flips=0;broken=missed=taken=false;
   fill(errors,errors+COUNT,0);
   u64 base=(e.pc>>sh)&~31ULL;
   u64 start=(nextpc>>5)==(base>>5)?nextpc:base;
   boundary=(base+32)<<sh;endpoint=0;
   for(u64 a=start;a<base+32;a+=sh?1:4){
     u64 pc=a<<sh;Edge item;
     for(auto&line:set(pc))if(line.pc==pc){item=line;break;}
     if(!item.pc)continue;
     if(!item.cond){endpoint=item.pc;boundary=item.next;break;}
     s[n++].a=item;
   }
   duplicate=false;outcome=boundary;
   double tail=1,other=1;
   for(int i=n-1;i>=0;i--){
      auto&b=s[i];auto pc=b.a.pc;
      bool pred=bp.predict_using_given_hist(0,0,pc,bp.active_hist,true);
      u64 PCBR=pc>>2;
      int cut=(Pupdatethreshold[INDUPDS]+Supdatethreshold[INDUPDS0]+updatethreshold)/2;
      int raw=SUMSC;
      if(TAGECONF==3)raw+=LongestMatchPred?max(cut-1,0):-cut;
      assert(pred==(raw>=0));
      int mag=abs(raw+(raw<0));
      int bucket=mag<8?mag/2:mag<32?4+(mag-8)/4:min(15,10+(mag-32)/16);
      b.k=(TAGECONF+4*(HitBank>0)+8*LongestMatchPred)*32+(pred?16+bucket:15-bucket);
      b.p=b.k+512*(int(i>0)+2*int(i+1<n));
      assert(0<=b.k&&b.k<512);
      b.h=all[b.k].estimate(pred?.75:.25,4);
      b.hp=pos[b.p].estimate(b.h,24);
      b.pred[REF]=pred;b.pred[CAL]=b.h>=.5;b.pred[TH40]=b.h>=(i+1<n?.4:.5);
      b.pred[MAP]=b.h>=(1-b.h)*tail;tail=max(b.h,(1-b.h)*tail);
      b.pred[PCAL]=b.hp>=.5;b.pred[PMAP]=b.hp>=(1-b.hp)*other;other=max(b.hp,(1-b.hp)*other);
   }
   for(int i=0;i<n;i++){
     duplicate|=s[i].a.next==boundary;
     for(int j=0;j<i;j++)duplicate|=s[i].a.next==s[j].a.next;
   }
   // Prescribe the first target and its representative. Only after a false
   // early stop may the remaining suffix choose an updated target.
   for(int rule=MERGE;rule<=LATE;rule++){
     for(int i=0;i<n;i++)s[i].pred[rule]=false;
     int start=0;
     while(start<n){
       double mass[33]{},score[33]{},p=1;
       auto target=[&](int j){return j==n?boundary:s[j].a.next;};
       for(int i=start;i<n;i++){
         double h=rule==PMERGE?s[i].hp:s[i].h;
         mass[i]=p*h;p*=1-h;
       }
       mass[n]=p;
       int best=start;
       for(int i=start;i<=n;i++){
          for(int j=start;j<=n;j++)if(target(j)==target(i))score[i]+=mass[j];
          if(score[i]>score[best]||(score[i]==score[best]&&mass[i]>mass[best]))best=i;
       }
       u64 dest=target(best);
       if(rule==EARLY||rule==LATE){
         for(int i=start;i<=n;i++)if(target(i)==dest){
           best=i;if(rule==EARLY)break;
         }
       }
       if(best<n)s[best].pred[rule]=true;
       start=best+1;
     }
   }
 }
 void observe(const Branch&e,bool ref){
   bool cond=e.type==COND;
   if(e.hit&&cond){
      global+=ref!=e.tk;
      auto&p=pending[e.id&511];p={e.id,-1,-1};
      if(reached>=n||s[reached].a.pc!=e.pc)broken=true;
      else{
        auto&b=s[reached];flips+=ref!=b.pred[REF];
        p={e.id,b.k,b.p};
        for(int j=0;j<COUNT;j++)errors[j]+=b.pred[j]!=e.tk;
        reached++;
      }
   }
   if(e.tk){
     taken=true;outcome=e.next;
     if(!e.hit)missed=true;
     else if(!cond&&endpoint!=e.pc)broken=true;
     // Update the shadow BTB only at the end of the actual packet.
     auto&ways=set(e.pc);int k=0;while(k<4&&ways[k].pc!=e.pc)k++;
     assert((k<4)==e.hit);if(k==4)k=3;
     for(;k;k--)ways[k]=ways[k-1];
     ways[0]={e.pc,e.next,cond};nextpc=e.next>>sh;
   }
 }
 void dump(const char*name,int mode){close();for(int i=0;i<5;i++)stats[i].dump(name,mode,i);}
};
}
