#include "../memory/v2reader.h"
#include <set>
#include <deque>
#include <iostream>
using namespace std;
int main(int argc,char **argv){
 assert(argc==2);
 set<u64> target={0x5cfeb5761757ULL,0x5cfeb5762217ULL,0x5cfeb5795f42ULL,0x5cfeb57a318bULL,0x5cfeb57a31bcULL};
 deque<V2> history;
 V2Reader in(argv[1]);in.scan(1800000,[&](int n,const V2&r){
   history.push_back(r);if(history.size()>17)history.pop_front();
   if(!target.erase(r.pc))return;
   int t=n-history.size()+1;
   for(auto&s:history){
     uint64_t v=0,ld=0;memcpy(&v,s.sval[0],8);memcpy(&ld,s.lval[0],8);
     cout<<dec<<t++<<" "<<hex<<s.pc<<" "<<dec<<int(s.dst[0])<<"/"<<int(s.dst[1])<<" <- ";
     for(int j=0;j<4;j++)if(int q=s.src[j])cout<<q<<" ";
     if(s.ld[0])cout<<" ld"<<int(s.lsize[0])<<" "<<hex<<s.ld[0]<<"="<<ld;
     if(s.sto[0])cout<<" st"<<int(s.ssize[0])<<" "<<hex<<s.sto[0]<<"="<<v;
     cout<<"\n";
   }
   cout<<"----\n";
 });
}
