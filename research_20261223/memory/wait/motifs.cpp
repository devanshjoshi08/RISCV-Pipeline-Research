#include <sstream>
#include "../hazard.hh"
#include "../byteorder.hh"
#include <deque>
#include <iomanip>
using namespace std;
struct Store{int ord;U val;array<B,8> regs;};
int main(int argc,char**argv){
   assert(argc==3);
   constexpr int n=1800000,warm=600000;
   Graph g(n,384,6,10,2);g.read(argv[1],true,false);
   Replay mem(g,warm);mem.ingest(argv[1]);Hazard h(g,mem,argv[1]);
   unique_ptr<roles::Proof> proof;
   unique_ptr<roles::ByteOrders> algebra;
   if(getenv("MOTIF_STRICT")){
      proof=make_unique<roles::Proof>(argv[1],n);roles::filter(*proof);
      algebra=make_unique<roles::ByteOrders>(*proof,argv[1],n);algebra->solve(4);algebra->select(2);
   }
   v2::Stream f(argv[1]);
   deque<Store> active;
   unordered_map<U,int> pcCount;
   vector<int> branches(n+1),calls(n+1),loads(n+1),stores(n+1);
   vector<string> lines;
   vector<U> id;
   int variants=0;
   for(int i=1;i<=n;i++){
       auto& t=g.times[i];auto& r=g.recs[i];auto& a=f.next();
       assert(r.pc==a.pc());
       int issue=t.ren+2;
       for(int j=0;j<r.parents;j++)issue=max(issue,g.times[r.producer[j]].done);
       auto& x=mem.m[i];
       branches[i]=branches[i-1]+(a.bytes[8]!=0);
       calls[i]=calls[i-1]+(a.bytes[120]==CALL||a.bytes[120]==ICALL||a.bytes[120]==RET);
       loads[i]=loads[i-1]+(x.read>0);stores[i]=stores[i-1]+(x.write>0);
       while(!active.empty()&&g.times[active.front().ord].ret<t.ren)active.pop_front();
       if(i>warm&&x.read==8){
          pcCount[r.pc]++;
          const Store *older=nullptr,*newer=nullptr;
          for(auto it=active.rbegin();it!=active.rend();it++){
              auto& y=mem.m[it->ord];
              if(y.store_addr>=x.address+8||y.store_addr+y.write<=x.address)continue;
              if(!newer)newer=&*it;
              else{older=&*it;break;}
          }
          if(older){
             int j=older->ord,k=newer->ord;
             auto& orig=mem.m[j];auto& alt=mem.m[k];
             auto&a1=h.slots[j];auto&a2=h.slots[k];
             int gap=a2.address[Common]-issue;
             if(orig.write==8&&orig.store_addr==x.address&&a1.address[All]<=issue&&gap>3){
                variants++;
                bool other=false;int firstReg=older->regs[4];
                for(int p=j+1;p<i&&!other;p++){
                    auto&m=mem.m[p];if(m.read&&m.address<x.address+8&&m.address+m.read>x.address)other=true;
                }
                bool exact2=alt.store_addr==x.address&&alt.write==8;
                bool hasRmw=x.write||orig.read||alt.read;
                int gpr=0;
                for(int l=12;l<=15;l++)if(a.bytes[l]>=3&&a.bytes[l]<=18)gpr++;
                ostringstream out;
                out<<argv[2]<<","<<j<<","<<k<<","<<i<<","<<hex<<g.recs[j].pc<<","<<g.recs[k].pc<<","<<r.pc<<dec
                   <<","<<i-j<<","<<i-k<<","<<gap<<","<<issue-a1.address[All]<<","<<g.times[j].ret-issue
                   <<","<<int(alt.write)<<","<<exact2<<","<<hasRmw<<","<<other
                   <<","<<branches[i]-branches[j-1]<<","<<calls[i]-calls[j-1]<<","<<stores[i-1]-stores[j-1]<<","<<loads[i-1]-loads[j-1]
                   <<","<<(firstReg&&firstReg==a.bytes[12])<<","<<(firstReg==6)<<","<<(a1.plain||a1.vector)<<","<<(a2.plain||a2.vector)
                   <<","<<gpr<<","<<(a.bytes[10]>=3&&a.bytes[10]<=18&&!a.bytes[11])<<","<<(a.bytes[10]>=32&&!a.bytes[11])
                   <<","<<(older->val==a.data(0))<<","<<(exact2&&newer->val==a.data(0));
                for(auto& regs:{older->regs,newer->regs}){
                   out<<",";
                   for(auto v:regs)out<<hex<<setw(2)<<setfill('0')<<int(v)<<dec;
                }
                out<<",";
                for(int k=8;k<16;k++)out<<hex<<setw(2)<<setfill('0')<<int(a.bytes[k])<<dec;
                if(proof){
                   auto p2=g.recs[k].pc;
                   auto c=proof->get(p2,true,0);
                   auto d=proof->get(p2,true,1);
                   out<<","<<algebra->lengths[p2].bound()<<","<<c.possible<<","<<d.possible;
                   for(int w=0;w<4;w++)out<<","<<max(a2.address[Best],a2.ready[w])-issue;
                   out<<","<<a2.address[LastAll]-issue<<","<<a2.address[All]-issue;
                }
                lines.push_back(out.str());id.push_back(r.pc);
             }
          }
       }
       if(x.write){
           array<B,8> regs{};copy_n(a.bytes+8,8,regs.begin());
           active.push_back({i,x.write==8?a.data(4):0,regs});
           while(active.size()>114)active.pop_front();
       }
   }
   cerr<<argv[2]<<","<<variants<<"\n";
   for(int i=0;i<variants;i++)cout<<lines[i]<<","<<pcCount[id[i]]<<'\n';
}
