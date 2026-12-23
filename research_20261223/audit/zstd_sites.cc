#include "../memory/v2reader.h"
#include "../memory/byteorder.hh"
#include <map>
#include <set>
#include <iostream>
#include <sstream>
using namespace std;
using W=uint64_t;
struct Site {
 int count=0;
 set<W> addresses,values,pages,versions[4];
 map<int,int> lengths;
 map<string,int> prods[4];
 V2 first{};
};
struct Producer {W pc=0;int n=0,load=0;W val=0;};
int main(int argc,char**argv){
 assert(argc==2);
 constexpr int n=1800000;
 map<W,Site> map;
 for(W pc:{0x5cfeb5761757ULL,0x5cfeb5762217ULL,0x5cfeb5795f42ULL,0x5cfeb57a318bULL,0x5cfeb57a31bcULL})map[pc];
 Producer p[256]{};
 W previous=0;
 V2Reader in(argv[1]);int got=in.scan(n,[&](int k,const V2&r){
   if(map.count(previous))map[previous].lengths[int(r.pc-previous)]++;
   previous=r.pc;
   if(map.count(r.pc)){
     auto&x=map[r.pc];
     if(!x.count++)x.first=r;
     else assert(equal(r.src,r.src+4,x.first.src));
     W v=0;memcpy(&v,r.sval[0],r.ssize[0]);
     x.addresses.insert(r.sto[0]);x.values.insert(v);
     x.pages.insert(r.sto[0]>>12);
     for(int j=0;j<4;j++)if(int src=r.src[j]){
       auto &q=p[src];x.versions[j].insert(q.n);
       ostringstream id;id<<hex<<q.pc<<dec<<"/"<<q.load;
       if(q.load>1)id<<"/"<<(uint16_t(v)==uint16_t(q.val)?"same":"different");
       x.prods[j][id.str()]++;
     }
   }
   for(int d:r.dst)if(d){W v=0;memcpy(&v,r.lval[0],8);p[d]={r.pc,k,r.lsize[0],v};}
 });assert(got==n);
 roles::Proof proof(argv[1],n);roles::filter(proof);roles::ByteOrders orders(proof,argv[1],n);orders.solve(4);
 for(auto&[pc,s]:map){
    assert(s.count&&s.first.ssize[0]<=8);auto&v=s.first;
    cout<<hex<<pc<<dec<<" count "<<s.count<<" ea "<<s.addresses.size()<<" pages "<<s.pages.size()<<" values "<<s.values.size()<<" first "<<hex<<v.sto[0]<<dec<<" width "<<int(v.ssize[0])<<" length";
    for(auto [l,c]:s.lengths)cout<<" "<<l<<"x"<<c;
    cout<<"\n";
    for(int i=0;i<4;i++)if(v.src[i]){
       cout<<"src "<<int(v.src[i])<<" versions "<<s.versions[i].size()<<" producers";
       for(auto [p,c]:s.prods[i])cout<<" "<<p<<"x"<<c;
       cout<<"\n";
    }
    for(int byteorder=0;byteorder<=2;byteorder++){
      orders.select(byteorder);cout<<"order "<<byteorder<<" masks ";
      for(auto test:{make_pair(false,0),make_pair(true,0),make_pair(true,1)})cout<<hex<<proof.get(pc,test.first,test.second).possible<<" "<<dec;
      cout<<"\n";
    }
 }
}
