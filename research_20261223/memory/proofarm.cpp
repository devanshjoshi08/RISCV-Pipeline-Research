// Mask-blind validation on independently labeled CBP scalar AArch64 stores.
#include "roleproof.hh"
#include "../frontier/trace.hh"
using namespace std;
struct Truth {int samples=0,mask=0,data=0,count=0;U form=0;};
struct TrackedByte {int i=0;B value=0;U pc=0;B width=0,offset=0,pos=0;};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
  roles::Proof p;
  int names[66];iota(names,names+66,1);
  U bits[66]{};
  Source f(argv[1]);Rec r;
  unordered_map<U,Truth> truth;
  unordered_map<U,TrackedByte> memory;
  bool inspect=getenv("INSPECT");int stores=0,dupes=0,checked=0,mismatch=0,eligible=0;
  for(int i=1;i<=n;i++){
      if(!f.read(r))throw runtime_error("short CBP");
      if(r.kind==1||r.kind==2){
         auto [it,newkey]=p.index.try_emplace(r.pc,int(p.pc.size()));
         if(newkey){p.pc.push_back(r.pc);p.one.emplace_back();}
         int id=it->second;
         auto& o=p.one[id];
         if(r.kind==1&&r.nin==1&&r.in[0]<32){
            int reg=r.in[0],v=names[reg];
            if(o.last!=-1){
               o.vary|=o.address!=r.ea;
               if((o.last==v&&o.address!=r.ea)||o.form!=U(reg))o.stable=false;
            }
            o.address=r.ea;o.form=reg;o.last=v;
            auto& list=p.values[v];
            if(list.empty()||list.back().pc!=id||list.back().ea!=r.ea)list.push_back({id,r.ea});
         }else o.stable=false;
         if(r.scalarload()&&i>warm)for(int k=0;k<r.size;k++){
            auto b=memory.find(r.ea+k);
            if(b!=memory.end()){
               checked++;
               if(b->second.value!=B(r.v[0].lo>>(8*k))){
                   mismatch++;auto&x=b->second;
                   if(inspect)cerr<<argv[2]<<","<<i<<","<<i-x.i<<","<<hex<<x.pc<<","<<r.pc<<dec<<","<<int(x.width)<<","<<int(x.offset)<<","<<int(x.pos)<<","<<int(r.size)<<","<<k<<","<<int(x.value)<<","<<int(B(r.v[0].lo>>(8*k)))<<"\n";
               }
            }
         }
         if(r.kind==2){
            stores+=i>warm;
            for(int k=0;k<r.size;k++)memory.erase(r.ea+k);
            bool simple=!r.upd&&r.nin==2+r.offset&&(r.size==2||r.size==4||r.size==8)&&r.in[r.nin-1]<31;
            U form=r.size;bool same=false;
            for(int j=0;j<r.nin;j++){
               simple&=r.in[j]<32;form=form*256+r.in[j]+1;
               for(int k=0;k<j;k++)same|=r.in[k]==r.in[j];
            }
            if(simple&&same)dupes+=i>warm;
            auto& z=p.state.table[r.pc];
            if(!simple||same)z.stable=false;
            if(simple&&!same&&names[r.in[r.nin-1]]>66){
               int rotation=int(((r.pc>>2)*0x9e3779b97f4a7c15ULL>>32)%r.nin);
               int which=(rotation+r.nin-1)%r.nin;
               int mask=(1<<r.nin)-1-(1<<which);
               auto& t=truth[r.pc];
               if(t.count)z.stable&=t.form==form&&t.mask==mask&&t.count==r.nin;
               t.count=r.nin;t.form=form;t.mask=mask;t.data=which;t.samples+=i>warm;
               z.simple=true;z.count=r.nin;
               U value=bits[r.in[r.nin-1]];
               if(r.size<8)value&=(1ULL<<(8*r.size))-1;
               roles::Occurrence e{r.ea,value,id,{}};
               for(int j=0;j<r.nin;j++)e.names[(j+rotation)%r.nin]=names[r.in[j]];
               p.events.push_back(e);
               for(int k=0;k<r.size;k++)memory[r.ea+k]={i,B(value>>(8*k)),r.pc,r.size,r.offset,B(k)};
               eligible+=i>warm;
            }
         }
      }
      for(int j=0;j<r.nout;j++){int s=r.out[j];names[s]=66+8*i+j;bits[s]=r.v[j].lo;}
  }
  if(inspect)return 0;
  for(int depth:{0,1,4}){
     p.solve(max(1,depth),depth!=0);
     for(int strict:{0,1})for(int c=2;c<=3;c++){
       int total=0,bad=0,falseMask=0,falseData=0,gen=0,exact=0,data=0,moved=0;
       for(auto [pc,k]:truth){
          if(k.count!=c||!p.state.table[pc].stable)continue;
          auto r=p.get(pc,strict);int n=k.samples;total+=n;
          if(k.data!=c-1)moved+=n;
          if(!r.valid){bad+=n;continue;}
          if(!(r.possible&(1<<k.mask)))falseMask+=n;
          if(!(r.datas&(1<<k.data)))falseData+=n;
          if(r.allowed!=(1<<c)-1)gen+=n;
          if(r.unique)exact+=n;
          if(has_single_bit(unsigned(r.datas)))data+=n;
       }
       cout<<argv[2]<<","<<depth<<","<<strict<<","<<c<<","<<stores<<","<<dupes<<","<<eligible<<","<<checked<<","<<mismatch<<","<<p.noise
       <<","<<total<<","<<bad<<","<<falseMask<<","<<falseData<<","<<gen<<","<<exact<<","<<data<<","<<moved<<endl;
     }
  }
}
