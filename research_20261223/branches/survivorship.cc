// Passive override, ordered completed labels. Test age-conditional outcome at fixed k.
// PIP trace omits wrong-path events. No IPC model; readiness may be affected by omission.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
using I=uint32_t;
struct Raw{U pc;I f,x,m,b;};
struct Vis{U pc,target,btb;I m,f,x,s;uint8_t y,q,forced,pre,action,warm,h,raw;};
static_assert(sizeof(Raw)==24&&sizeof(Vis)==48);
struct E{
 U pc; I f,x,m;
 bool q,e;unsigned loc;
 I older;
 bool valid;
};
struct Count {
 int n=0,bad=0;
 void train(bool e){++n;bad+=e;if(n>=128){n=(n+1)/2;bad=(bad+1)/2;}}
 bool vote()const{return bad*3>=n*2&&bad*2-n>=6;}
 double cost(bool miss)const{
    double p=(bad+0.5)/(n+1.);return -log2(miss?p:1-p);
 }
};
struct Score{
 int flips=0,gains=0,loss=0,net=0;
 long gainclock=0,costclock=0,fullcost=0;
 double bits=0;
 void take(const Count&v,bool e,int gap){
   bits+=v.cost(e);
   if(!v.vote())return;
   flips++;gains+=e;loss+=!e;net+=e?1:-1;
   if(e)gainclock+=min(max(gap-2,0),24);
   else{costclock+=min(gap,24)+12;fullcost+=gap+12;}
 }
};
struct Bin {int n=0,miss=0;long age=0;};
struct Table{Count all,live,alone;Bin roi[2];};
struct Pc{array<Table,2> t;array<Table,32> h;};
int main(int argc,char**argv){
 assert(argc==4);
 bool pip=atoi(argv[3])==0;
 I warm=pip?400000:2000000,end=pip?2400000:3500000;
 ifstream in(argv[1],ios::binary);assert(in);vector<E> a;
 Raw r{};Vis z{};
 unordered_map<U,I> hist;
 I m=0,f=0,last=0;
 while(pip?bool(in.read((char*)&r,sizeof(r))):bool(in.read((char*)&z,sizeof(z)))){
   E e{};
   if(pip)e={r.pc,r.f,r.x,r.m,bool(r.b&2),bool((r.b^(r.b>>1))&1),0,last,true};
   else e={z.pc,z.f,z.x,z.m+1,bool(z.q),z.y!=z.q,0,last,bool(z.btb)&&!z.forced};
   if(e.m>end)break;
   assert(e.m>m&&e.f>=f);m=e.m;f=e.f;
   if(!e.x&&e.m<=warm)continue;
   assert(e.x>=e.f);
   auto& p=hist[e.pc];e.loc=p;p=((p<<1)|(e.q^e.e))&15;
   last=max(last,e.x);
   a.push_back(e);
 }
 for(I k:{0,8,12,16,20,24,32,48,64,96,128,192}){
   unordered_map<U,Pc> t;unsigned j=0;
   struct Row{int n=0,m=0,c=0,u=0,oracle=0;long sum=0;Score s[6];} row[2];
   for(auto&e:a){
      // No score looks at current latency, except as eligibility for a query at age k.
      I now=e.f+k;
      while(j<a.size()&&a[j].x+2<=now){
         auto&v=a[j++];
         if(!v.valid)continue;
         auto& p=t[v.pc];
         for(Table*w:{&p.t[v.q],&p.h[(v.loc<<1)|v.q]}){
            w->all.train(v.e);
            if(v.x>v.f+k){w->live.train(v.e);if(v.older<=v.f+k)w->alone.train(v.e);}
         }
      }
      if(e.m<=warm||!e.valid||e.x<=now)continue;
      bool alone=e.older<=now;
      auto&p=t[e.pc];auto&x=p.t[e.q];auto&y=p.h[(e.loc<<1)|e.q];
      int gap=e.x-now;
      for(int b=0;b<=int(alone);++b){
         auto&z=row[b];
         z.n++;z.m+=e.e;z.c+=gap>2;z.u+=e.e&&gap>2;z.sum+=e.e*min(max(gap-2,0),24);
         int h=0;for(Table*w:{&x,&y}){
            for(auto*v:{&w->all,&w->live,&w->alone})z.s[h++].take(*v,e.e,gap);
         }
         auto& o=x.roi[b];o.n++;o.miss+=e.e;o.age+=gap;
      }
   }
   for(auto&[pc,p]:t)for(int q=0;q<2;++q)for(int b=0;b<2;++b){
      auto&v=p.t[q].roi[b];int gain=v.miss*2-v.n;row[b].oracle+=max(gain,0);
      if(gain>=50)cerr<<argv[2]<<','<<k<<','<<b<<','<<hex<<pc<<dec<<','<<q<<','<<v.n<<','<<v.miss<<','<<gain<<','<<v.age<<'\n';
   }
   for(int b=0;b<2;b++){
      auto&z=row[b];
      for(int h=0;h<6;h++){
         auto&w=z.s[h];
         cout<<argv[2]<<','<<k<<','<<b<<','<<h<<','<<z.n<<','<<z.m<<','<<z.c<<','<<z.u<<','<<z.sum<<','<<z.oracle<<','<<w.flips<<','<<w.gains<<','<<w.loss<<','<<w.net<<','<<w.gainclock<<','<<w.costclock<<','<<w.fullcost<<','<<w.bits<<'\n';
      }
   }
 }
}
