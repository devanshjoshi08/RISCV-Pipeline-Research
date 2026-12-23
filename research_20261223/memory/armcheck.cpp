#include "../frontier/trace.hh"
#include <array>
#include <iostream>
#include <unordered_map>
#include <algorithm>
using namespace std;
struct Cell {int at=0,change=0,last=0;U pc=0;B data=0,prev=0;};
struct Stats {long long checked=0,bad=0,again=0,history=0,samefirst=0,traced=0,tracedbad=0;};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
  int names[66]{};U bits[66]{};
  int changed=0,jumps=0,kernel=0;
  Source f(argv[1]);Rec r;U next=0,prior=0;
  unordered_map<U,Cell> mem;
  unordered_map<U,bool> unreliable;
  unordered_map<U,int> frequency;
  Stats stats[4]{};
  for(int i=1;i<=n;i++){
      if(!f.read(r))throw runtime_error("short cbp");
      if(i>1&&(next!=r.pc||((prior^r.pc)>>63))){changed++;jumps+=next!=r.pc;kernel+=(prior^r.pc)>>63;}
      next=r.target;prior=r.pc;
      if(r.scalarload())for(int j=0;j<r.size;j++){
         auto& c=mem[r.ea+j];B value=B(r.v[0].lo>>(j*8));int bin=3;
         if(c.at){
            int gap=i-c.at;bin=changed!=c.change?2:gap<=384?0:1;
         }
         auto&s=stats[bin];
         if(i>warm){
           if(c.at){
              s.checked++;
              if(value!=c.data){
                 s.bad++;unreliable[c.pc]=true;
                 if(c.last){s.again++;s.samefirst+=c.prev==c.data;}
              }
           }
           if(c.last){s.traced++;s.tracedbad+=value!=c.prev;}
         }
         c.last=i;c.prev=value;
      }
      if(r.kind==2){
         for(int j=0;j<r.size;j++)mem.erase(r.ea+j);
         bool simple=!r.upd&&r.nin==2+r.offset&&(r.size==2||r.size==4||r.size==8)&&r.in[r.nin-1]<31;
         for(int j=0;j<r.nin;j++){
            simple&=r.in[j]<32;
            for(int k=0;k<j;k++)simple&=r.in[k]!=r.in[j];
         }
         if(simple&&names[r.in[r.nin-1]]){
            U val=bits[r.in[r.nin-1]];
            for(int j=0;j<r.size;j++)mem[r.ea+j]={i,changed,0,r.pc,B(val>>(j*8)),0};
            frequency[r.pc]+=i>warm;
         }
      }
      for(int j=0;j<r.nout;j++){names[r.out[j]]=i;bits[r.out[j]]=r.v[j].lo;}
  }
  int affected=0;for(auto [pc,_]:unreliable)affected+=frequency[pc];
  for(int b=0;b<4;b++){
      auto& s=stats[b];
      cout<<argv[2]<<","<<b<<","<<changed<<","<<jumps<<","<<kernel<<","<<frequency.size()<<","<<unreliable.size()<<","<<affected
          <<","<<s.checked<<","<<s.bad<<","<<s.again<<","<<s.samefirst<<","<<s.traced<<","<<s.tracedbad<<endl;
  }
}
