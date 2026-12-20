#include "phase.hpp"
#include <iostream>
#include <vector>
#include <random>
#include <set>
using U=uint32_t;
void check(U w,U k,U p,U policy){
  Phase q(w,k,p,policy);
  std::set<U> state;
  std::vector<U> edges={0};
  if(w==10){
    for(U h=0;h<1024;h++)for(U y=0;y<2;y++){
      U t=q.next(h,y);
      U raw=((q.decode(h)<<1)|y);
      assert(q.decode(t)==(raw&q.low));
      assert(q.full(t)==(raw==q.extend(raw)));
      if(!q.repeat(t))assert(t==raw);
      assert(q.next(q.mask^h,!y)==(q.mask^t));
    }
    for(size_t i=0;i<edges.size();i++)for(U y=0;y<2;y++){
      U t=q.next(edges[i],y);if(state.insert(t).second)edges.push_back(t);
    }
    if(policy!=3)assert(state.size()==1024);
  }
  std::mt19937 rng(31);
  U h=0,truth=0,age=q.phase;
  for(int i=0;i<200000;i++){
    U y=(i%2000<1280)?((truth>>(p-1))&1):rng()&1;
    U raw=((truth<<1)|y)&q.mask;
    bool full=true;
    for(U j=p;j<w;j++)if(((raw>>j)^(raw>>(j-p)))&1)full=false;
    if(full && q.full(h))age=policy==2?((age+1)&q.phase):std::min(q.phase,age+1);
    else age=0;
    truth=raw;h=q.next(h,y);
    assert(q.decode(h)==(truth&q.low));
    assert(q.full(h)==full);
    if(full&&policy!=3)assert((h^truth)==((q.phase-age)<<k));
  }
  std::cout<<w<<" "<<k<<" "<<p<<" "<<policy<<" pass states "<<state.size()<<"\n";
}
int main(){
 for(U m:{1,2,3})for(U k:{2,3,4,5,6,7,8})for(U p=1;p<=k/2;p++)check(10,k,p,m);
 for(U m:{1,2,3})for(U k:{20,22,24,26})for(U p:{1,2,3,4,6,8})check(30,k,p,m);
}
