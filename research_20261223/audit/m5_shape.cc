#include "../frontier/trace.hh"
#include <array>
#include <deque>
#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_map>
#include <map>
using namespace std;
struct R{U pc,ea;int i,kind,size,base,upd,offset;string in,out;bool taken;int cls;};
int main(int argc,char**argv){
 Source input(argv[1]);deque<R> s,h;unordered_map<U,int> total,haspair;map<array<U,3>,int> triples;bool detailed=argc>2;
 U trigger=detailed?strtoull(argv[2],nullptr,16):0;
 int limit=1800000,warm=600000;int examples=0;
 for(int i=1;i<=limit;i++){
  Rec a;assert(input.read(a));string src,dst;
  for(int k=0;k<a.nin;k++)src+=to_string(a.in[k])+"_";
  for(int k=0;k<a.nout;k++)dst+=to_string(a.out[k])+"_";
  int cls=-1;
  if(a.kind==2&&a.size==8&&a.nin==2+a.offset)cls=a.in[1+a.offset]>=32&&a.in[1+a.offset]<64;
  if(a.kind==1&&a.size==8&&a.nout==1)cls=a.out[0]>=32&&a.out[0]<64;
  R r{a.pc,a.ea,i,a.kind,a.size,a.nin?a.in[0]:-1,a.upd,a.offset,src,dst,bool(a.taken),cls};
  while(!s.empty()&&(s.front().i+384<i||s.size()>114))s.pop_front();
  h.push_back(r);if(h.size()>410)h.pop_front();
  if(a.kind==2){s.push_back(r);continue;}
  if(i<=warm||a.kind!=1||a.size!=8)continue;
  total[r.pc]++;
  R* b=nullptr;R*f=nullptr;
  for(auto it=s.rbegin();it!=s.rend();++it){
    if(it->ea>=r.ea+8||it->ea+it->size<=r.ea)continue;
    if(!b)b=&*it;
    else {f=&*it;break;}
  }
  if(!b||!f||f->size!=8||f->ea!=r.ea||r.cls<0||f->cls!=r.cls)continue;
  haspair[r.pc]++;triples[{f->pc,b->pc,r.pc}]++;
  int jumps=0,br=0,st=0,ld=0;
  for(auto&v:h)if(v.i>f->i&&v.i<r.i){
   jumps+=v.taken;br+=v.kind>=3&&v.kind<=5||v.kind>=9;
   ld+=v.kind==1;st+=v.kind==2;
  }
  if(detailed&&r.pc==trigger&&examples<1){
   examples++;
   for(auto&v:h)if(v.i>=f->i-6){
    long long delta=v.kind==1||v.kind==2?static_cast<long long>(v.ea-r.ea):0;
    cout<<v.i-r.i<<","<<hex<<v.pc<<dec<<","<<v.kind<<","<<v.size<<","<<delta<<","<<v.in<<","<<v.out<<","<<v.upd<<","<<v.offset<<","<<v.taken<<'\n';
   }
  }
  if(!detailed)cout<<hex<<f->pc<<','<<b->pc<<','<<r.pc<<dec<<','<<r.cls<<','<<i-f->i<<','<<i-b->i<<','<<jumps<<','<<br<<','<<ld<<','<<st<<','<<f->base<<','<<b->base<<','<<r.base<<','<<f->upd<<','<<b->upd<<','<<r.upd<<','<<b->size<<','<<b->cls<<'\n';
 }
 for(auto&[pc,n]:total)if(haspair[pc])cerr<<hex<<pc<<dec<<','<<n<<','<<haspair[pc]<<'\n';
}
