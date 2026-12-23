// B30 passive transfer. Program order EA availability and delayed branch labels.
#define B6_LIB
#include "predicate.cc"
#include <unordered_set>
namespace arrivals{
struct Tag{
 array<array<int,4>,64> tag{};
 bool hit(u64 x){
    x^=x>>19;x^=x>>9;x^=x>>37;
    auto&r=tag[(x>>4)&63];int t=1+int((x^(x>>12)^(x>>23)^(x>>36))&4095);
    int a=0;while(a<4&&r[a]!=t)++a;
    for(int j=min(a,3);j;j--)r[j]=r[j-1];r[0]=t;return a<4;
 }
};
struct Lru{
 vector<array<u64,8>> rows;
 Lru(int kb):rows(kb*2){}
 bool hit(u64 x){
    auto&r=rows[x%rows.size()];int a=0;while(a<8&&r[a]!=x+1)++a;
    for(int j=min(a,7);j;j--)r[j]=r[j-1];r[0]=x+1;return a<8;
 }
};
struct V{
 int n=0,w=0;void add(bool y){++n;w+=y;if(n>=128){n/=2;w=(w+1)/2;}}
 bool reverse()const{return 3*w>=2*n&&2*w-n>=6;}
};
struct B{
 int n=0,miss=0,good=0,bad=0;
 void log(bool e,bool f){++n;miss+=e;if(f){good+=e;bad+=!e;}}
 int net()const{return good-bad;}
};
enum Mode{FIX,CONF,OFFSET,SEEN,SHARED,PRIVATE,L1,L2,ABC_LAST,ABC_ACTIVE,ABC_MIX,COLD,CONF_PRIV,COUNT};
const char*const label[]={"bias","confidence","offset","exact","shared","private","L1","L2","abc_last","abc_miss","abc_mix","cold","conf_priv"};
struct Slot{V bin[COUNT][8];B report[2][COUNT];};
struct Prev{bool valid=false,y=false,trained=false,answer=false,correlated=false;};
struct Demand{int n=-1;u64 ea=0;bool seen=false,shared=false,local=false,l1=false,l2=false;};
struct Label{int n;u64 pc,ea;bool q,y;int code[COUNT];};
struct Fresh{
 int delay,start,bn=0,bm=0;deque<MemU> updates;deque<Label> train;
 unordered_map<u64,Tag> local;
 unordered_map<u64,unordered_set<u64>> seen;
 unordered_map<u64,array<Slot,2>> pc;
 unordered_map<u64,unordered_map<u64,Prev>> memory;
 Tag shared;Lru l1{32},l2{512};
 Demand recent[128]{};
 B summary[3][COUNT];
 Fresh(int d,int s,int w):delay(d),start(getenv("TOUCH_WARM")?atoi(getenv("TOUCH_WARM")):s){}
 void drain(int i){
   while(!updates.empty()){
      auto&u=updates.front();bool a=l1.hit(u.ea>>6),b=l2.hit(u.ea>>6);
      auto&x=recent[u.n&127];
      if(!u.m.write&&x.n!=u.n){
          auto p=u.m.pc;
          x=Demand{u.n,u.ea,!seen[p].insert(u.ea).second,shared.hit(scramble(p)^u.ea),local[p].hit(u.ea),a,b};
      }
      updates.pop_front();
   }
   while(!train.empty()&&train.front().n+delay<=i){
      auto&z=train.front();auto&sl=pc[z.pc][z.q];
      for(int h=0;h<COUNT;h++)sl.bin[h][z.code[h]].add(z.q!=z.y);
      auto&r=memory[z.pc][z.ea];r.valid=true;r.y=z.y;
      if(!r.trained){if(z.q!=z.y){r.trained=true;r.answer=z.y;r.correlated=true;}}
      else if(r.answer!=z.y)r.correlated=false;
      train.pop_front();
   }
 }
 void observe(const Macro&a,int i,Reference::Guess g,InputLoad src){
   bool err=g.pred!=a.taken;
   if(i>=start){bn++;bm+=err;}
   if(!src.valid()||i<=src.n||i>src.n+64)return;
   auto&u=recent[src.n&127];if(u.n!=src.n||u.ea!=src.ea)return;
   auto&v=pc[a.pc][g.pred];auto&last=memory[a.pc][u.ea];int prev=last.valid?last.y:2;
   Label z{i,a.pc,u.ea,g.pred,a.taken,{0,g.confidence,int(u.ea>>3&7),u.seen,u.shared,u.local,u.l1,u.l2,prev,last.correlated?int(last.answer):2,prev,u.local,int(u.local)+2*g.confidence}};
   train.push_back(z);
   if(i<start)return;
   for(int k=0;k<COUNT;k++){
      bool go=v.bin[k][z.code[k]].reverse();
      if((k==ABC_LAST||k==ABC_ACTIVE)&&z.code[k]==2)go=false;
      if(k==COLD&&u.local)go=false;
      summary[0][k].log(err,go);v.report[0][k].log(err,go);
      if(!u.l1)summary[1][k].log(err,go);
      if(!u.l2){summary[2][k].log(err,go);v.report[1][k].log(err,go);}
   }
 }
 void report(const char*id){
   for(int j=0;j<3;j++)for(int k=0;k<COUNT;k++){
      auto&z=summary[j][k];cout<<id<<','<<j<<','<<label[k]<<','<<bn<<','<<bm<<','<<z.n<<','<<z.miss<<','<<z.good<<','<<z.bad<<','<<z.net()<<'\n';
   }
   for(auto&[p,t]:pc)for(int d=0;d<2;d++)for(int q=0;q<2;q++)for(int k=0;k<COUNT;k++){
      auto&r=t[q].report[d][k];
      if(r.good+r.bad<20)continue;
      cerr<<id<<','<<d<<','<<hex<<p<<dec<<','<<q<<','<<label[k]<<','<<r.n<<','<<r.miss<<','<<r.good<<','<<r.bad<<','<<r.net()<<'\n';
   }
 }
};
}
int main(int argc,char**argv){return run_study<arrivals::Fresh>(argc,argv);}
