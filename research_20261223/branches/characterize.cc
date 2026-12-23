#include "timing.h"
#include <cmath>
using namespace std;
struct Segment{
 long n=0,p=0,t=0,m=0,c=0,l=0,lt=0,lm=0,first=0,ast=0;
 array<long,2> charge={};
 u32 last_f=0,last_x=0;
 void add(const Timed &e){
   n++; p+=e.pred(); t+=e.taken(); m+=e.miss();
   c+=e.cost;
   long d=e.x()-e.f();
   l+=d; lt+=d*e.taken(); lm+=d*e.miss(); charge[e.pred()]+=d*e.miss();
   first+=e.miss()&&e.f()>last_x;
   ast+=d*(e.miss()&&e.f()>last_x);
   last_f=e.f(); last_x=e.x();
 }
};
int main(int argc,char**argv){
 assert(argc==3);
 map<u64,Segment> S;
 stream(argv[2],[&](const Timed &e,int i,int){if(e.kind()==3&&i>=400000) S[e.pc].add(e);});
 for(auto &pr:S){
   auto s=pr.second;
   if(!s.m)continue;
   printf("%s,%llx,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",argv[1],(unsigned long long)pr.first,s.n,s.p,s.t,s.m,s.c,s.l,s.lt,s.lm,s.first,s.ast,s.charge[0],s.charge[1]);
 }
}
