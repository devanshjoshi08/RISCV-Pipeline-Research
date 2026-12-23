/* Identify how often the proposed SIMD index is nonzero, and value asymmetry.
 * No opcode inferred. Reads the existing raw record interface, ignoring uops. */
#include "../../frontier/trace.hh"
#include <iostream>
#include <set>
using namespace std;
int main(int argc, char**argv){
  cout<<"trace,pc,occurrences,unknown_index,nonzero_index,distinct_index,distinct_halves,unaligned_base,adjacent_pair,base_distinct\n";
  for(int arg=1;arg<argc;arg++){
    Source s(argv[arg]);Rec r;Val v[66]={};bool known[66]={};U next=0,old=0,prev=0;
    int n=0;
    struct C{int all=0,unknown=0,nz=0,halves=0,unaligned=0,pair=0;set<U> indices, bases;} c[2];
    while(s.read(r)){
      if(r.pc!=next){fill_n(known,66,false);prev=0;}
      next=r.target;
      if (r.pc==0xffff7fc54480ull || r.pc==0xffff7fc54484ull){
        auto which=r.pc==0xffff7fc54484ull;
        assert(r.kind==6&&r.nin==3&&r.nout==0&&r.in[0]==(which?10:23)&&r.in[1]==9&&r.in[2]==32);
        auto &t=c[which];t.all++;
        auto b=r.in[0];
        if(!known[9]||!known[32]||!known[b])t.unknown++;
        else{
          auto addr=v[b].lo;
          t.nz+=v[9].lo!=0;t.indices.insert(v[9].lo);t.bases.insert(addr);
          t.halves+=v[32].lo!=v[32].hi;t.unaligned+=(addr%16)!=0;
          t.pair+=which&&prev+4==r.pc&&old+16==addr;old=addr;
        }
      }
      prev=r.pc;n++;
      for(int j=0;j<r.nout;j++){known[r.out[j]]=true;v[r.out[j]]=r.v[j];}
    }
    assert(n==2400000);
    const char*base=strrchr(argv[arg],'/');base=base?base+1:argv[arg];
    for(int i=0;i<2;i++){auto&t=c[i];cout<<base<<","<<(i?"4484":"4480")<<","<<t.all<<","<<t.unknown<<","<<t.nz<<","<<t.indices.size()<<","<<t.halves<<","<<t.unaligned<<","<<t.pair<<","<<t.bases.size()<<"\n";}
  }
}
