// Independent scalar-only probe. At a hidden write candidate, follow each half
// to the first subsequent scalar load before any explicit overlapping store.
// Distinguish changed prior observations using only exact scalar loads/stores.
#include "../../frontier/trace.hh"
#include <iostream>
#include <unordered_map>
using namespace std;
struct Obs{U before=0, after=0; bool prior=false; int source=-1;};
struct Counts{int all=0,verified=0,match=0,prior=0,changed=0,rescued=0;};
int main(int argc,char**argv){
  cout<<"file,pc,offset,candidates,scalar_read,matched,prior_scalar_known,changed,changed_matched\n";
  for(int a=1;a<argc;a++){
    Source tr(argv[a]); Rec r; Val reg[66]={}; bool ok[66]={}; ok[65]=true; U next=0;
    unordered_map<U,Obs> mem; int n=0;Counts c[4];
    while(tr.read(r)){
      n++;
      if(next!=r.pc){fill_n(ok,65,false);mem.clear();}
      next=r.target;
      if(r.pc==0xffff7fc54480ull||r.pc==0xffff7fc54484ull){
        int index=r.in[0];assert(r.nin==3&&r.kind==6&&ok[index]&&ok[9]&&ok[32]&&reg[9].lo==0);
        for(int j=0;j<2;j++){
          auto &o=mem[reg[index].lo+8*j];
          if(o.source!=-1)o.prior=false;
          o.source=2*int(r.pc==0xffff7fc54484ull)+j;
          o.after=j?reg[32].hi:reg[32].lo;c[o.source].all++;
        }
      }else if(r.kind==2){
        int id=r.nin?r.in[r.nin-1]:-1;
        if(r.size==8&&!(r.ea%8)&&r.nin==2+r.offset&&(id<31||id==65)&&id>=0&&ok[id]){
          mem[r.ea]=Obs{reg[id].lo,0,true,-1};
        }else for(U p=r.ea&~U(7);p<r.ea+r.size;p+=8)mem.erase(p);
      }else if(r.kind==1&&r.size==8&&!(r.ea%8)&&r.nout==1+r.upd&&(!r.upd||r.nin)){
        int which=0;
        if(r.upd){
          bool a0=r.in[0]==r.out[0],a1=r.in[0]==r.out[1];which=(a0==a1)?-1:int(a0);
        }
        if(which>=0&&r.out[which]<31){
          auto&o=mem[r.ea]; U data=r.v[which].lo;
          if(o.source!=-1){
            auto&s=c[o.source];s.verified++;s.match+=o.after==data;s.prior+=o.prior;
            s.changed+=o.prior&&o.before!=data;
            s.rescued+=o.prior&&o.before!=data&&o.after==data;
          }
          o=Obs{data,0,true,-1};
        }
      }
      for(int i=0;i<r.nout;i++)if(r.out[i]!=65){reg[r.out[i]]=r.v[i];ok[r.out[i]]=true;}
    }
    assert(n==2400000);
    const char*base=strrchr(argv[a],'/');base=base?base+1:argv[a];
    for(int i=0;i<4;i++){auto&s=c[i];cout<<base<<","<<(i>=2?"4484":"4480")<<","<<8*(i%2)<<","<<s.all<<","<<s.verified<<","<<s.match<<","<<s.prior<<","<<s.changed<<","<<s.rescued<<"\n";}
  }
}
