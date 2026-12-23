#include "roles.hh"
using namespace std;using namespace roles;
struct Tally {
  long long total=0,simple=0,stable=0,eligible=0,changed=0,monodata=0,first=0,last=0,mid=0,exclude=0,xfirst=0,xlast=0,xmid=0;
  long long bad=0,mixed=0,addr_bad=0,allbut=0,heldout=0,inconsistent=0,label_bad=0,data_bad=0;
  long long ea_edges=0,forced=0,disjoint=0,moving=0;
  void out(string id,int group){
     cout<<id<<","<<group<<","<<total<<","<<simple<<","<<stable<<","<<eligible<<","<<changed<<","<<monodata<<","<<first<<","<<last<<","<<mid
       <<","<<exclude<<","<<xfirst<<","<<xlast<<","<<xmid<<","<<bad<<","<<mixed<<","<<addr_bad<<","<<allbut
       <<","<<heldout<<","<<inconsistent<<","<<label_bad<<","<<data_bad
       <<","<<ea_edges<<","<<forced<<","<<disjoint<<","<<moving<<endl;
  }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);
  State train,full;unordered_map<U,int> instances;
  v2::Stream f(argv[1]);Tally group[4]{};
  for(int i=1;i<=n;i++){
      auto&r=f.next();
      if(i<=warm)train.observe(i,r);
      else if(r.address(4))instances[r.pc()]++;
      full.observe(i,r);
  }
  for(auto [pc,z]:full.table){
     int m=instances[pc];if(!m)continue;
     auto& u=train.table[pc];auto& t=group[z.simple?z.count:0];t.total+=m;
     if(!z.simple)continue;
     t.simple+=m;if(!z.stable)continue;
     t.stable+=m;
     if(z.changed)t.changed+=m;
     if(!z.legal)t.mixed+=m;
     if(z.contradictory)t.addr_bad+=m;
     if(z.bad()){t.bad+=m;continue;}
     t.eligible+=m;
     if(has_single_bit(unsigned(z.legal))){
        t.monodata+=m;
        if(z.legal==1)t.first+=m;
        else if(z.legal==(1<<(z.count-1)))t.last+=m;
        else t.mid+=m;
     }
     if(z.excluded){
       t.exclude+=m;
       if(z.excluded==1)t.xfirst+=m;
       else if(z.excluded==(1<<(z.count-1)))t.xlast+=m;
       else t.xmid+=m;
     }
     if(z.excluded&&popcount(unsigned(z.needed|z.excluded))==z.count)t.allbut+=m;
     if(u.stable&&u.simple&&u.seen&&!u.bad()&&u.excluded){
        t.heldout+=m;
        if(z.excluded!=u.excluded)t.inconsistent+=m;
     }
     if(z.excluded&&z.excluded!=(1<<(z.count-1)))t.label_bad+=m;
     if(!(z.legal&(1<<(z.count-1))))t.data_bad+=m;
     if(z.needed)t.ea_edges+=m;
     if(z.needed&(1<<(z.count-1)))t.forced+=m;
     if(z.needed&&z.excluded)t.disjoint+=m;
     if(popcount(unsigned(z.needed))==z.count)t.moving+=m;
  }
  for(int k=0;k<4;k++)group[k].out(argv[2],k);
}
