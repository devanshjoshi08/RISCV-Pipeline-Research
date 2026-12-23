#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=uint64_t;
struct Token{U pc,dir;};
constexpr U N=128;
using Seq=std::vector<Token>;
Seq readseq(const char*path){
  Seq x;auto f=std::fopen(path,"rb");assert(f);
  Token t{};while(std::fread(&t,sizeof(t),1,f)==1)x.push_back(t);
  assert(std::feof(f));std::fclose(f);return x;
}
bool equalblock(const Seq&a,const Seq&b,U i,U j){
  for(U k=0;k<N;++k){
    if(a[i-k].dir!=b[j-k].dir||a[i-k].pc-a[i].pc!=b[j-k].pc-b[j].pc)return false;
  }
  return true;
}
struct Found{U index=0;bool matched=false;U count=0,diverse=0;};
int main(int argc,char**argv){
 assert(argc==3);auto x=readseq(argv[1]),y=readseq(argv[2]);
 std::unordered_map<U,Found> seen;
 U blocks=0,rich=0,exact=0,nrich=0;
 constexpr U P=0x9e3779b185ebca87ULL;
 U weight=1;for(U j=1;j<N;j++)weight*=P;U factor=weight*P;
 for(int k=0;k<2;k++){
    auto &a=k?y:x;U h=0;
    auto token=[&](U i){return (i?(a[i].pc-a[i-1].pc)*2:0)+a[i].dir;};
    for(U i=0;i<a.size();i++){
       h=P*h+token(i);
       if(i>=N)h-=factor*token(i-N);
       if(i+1<N)continue;
       // PC deltas only within each window. The first outcome is retained.
       U start=i+1-N;
       U key=h-weight*(token(start)-a[start].dir);
       if(k==0){
          if((i+1)%N)continue;
          auto&slot=seen[key];
          std::unordered_set<U>pcs;
          for(U j=0;j<N;j++)pcs.insert(a[i-j].pc);
          if(slot.index)assert(equalblock(x,x,slot.index,i));
          slot.index=i;slot.count++;blocks++;
          if(pcs.size()>=16){slot.diverse++;rich++;}
       }else{
          auto it=seen.find(key);
          if(it==seen.end()||it->second.matched)continue;
          auto&slot=it->second;
          if(!equalblock(x,y,slot.index,i))continue;
          slot.matched=true;exact+=slot.count;nrich+=slot.diverse;
       }
    }
 }
 std::cout<<blocks<<","<<exact<<","<<rich<<","<<nrich<<"\n";
}
