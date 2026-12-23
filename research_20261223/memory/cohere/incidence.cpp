#include "../cbp.h"
#include <iostream>
#include <unordered_map>
#include <map>
using namespace std;
template<int bits,int ways>
struct Cache{
 vector<array<u64,ways>> sets;
 Cache():sets(1<<bits){}
 bool access(u64 line){
   auto& s=sets[line&((1<<bits)-1)];
   u64 t=line+1;
   for(auto& x:s){swap(x,t);if(t==line+1)return true;if(!t)return false;}
   return false;
 }
};
struct Counters{long long count=0,split=0,one=0,two=0,iso=0,far=0,fariso=0,end=0,ind=0;};
struct Candidate{u64 line;int at,category;bool far;};
static void run(string path,int warm,int limit){
 Reader r(path);Inst a;
 Cache<8,8> first;Cache<12,16> second;
 array<Counters,6> event{};
 vector<Candidate> waiting;
 for(int n=1;n<=limit;n++){
    require(r.next(a),"truncated");
    bool load=a.load();
    if(!load&&!a.store())continue;
    int category=0;
    if(a.size<=8)category=0;
    else if(a.size==16)category=(a.nvalue()==2&&a.dst[a.first()]<32)?1:2;
    else if(a.size<=32)category=3;
    else category=4;
    auto lo=a.ea/64,hi=(a.ea+a.size-1)/64;
    bool low=false,high=false,deep=false;
    for(u64 l=lo;l<=hi;l++){
      bool miss=!first.access(l);
      if(l==lo)low=miss;if(l==hi)high=miss;
      if(miss&&!second.access(l/2))deep=true;
    }
    if(!waiting.empty()){
       int keep=0;
       for(auto c:waiting){
          if(n-c.at>32){event[c.category].iso++;event[c.category].fariso+=c.far;}
          else if(c.line<lo||c.line>hi)waiting[keep++]=c;
       }
       waiting.resize(keep);
    }
    if(!load||n<=warm)continue;
    auto& e=event[category];e.count++;
    if(hi==lo)continue;
    e.split++;
    if(low!=high)e.one++;
    if(low&&high){
       e.two++;e.far+=deep;e.end+=(hi/2!=lo/2);
       waiting.push_back({hi,n,category,deep});
    }
 }
 path=path.substr(path.rfind('/')+1);
 for(int k=0;k<5;k++){
    auto& e=event[k];
    cout<<path<<","<<limit-warm<<","<<k<<","<<e.count<<","<<e.split<<","<<e.one<<","<<e.two<<","<<e.iso<<","<<e.far<<","<<e.fariso<<","<<e.end<<"\n";
 }
 cout.flush();
}
int main(int argc,char**argv){
 cout<<"trace,inst,category,loads,split,one,both,isolated,lower_miss,iso_lower_miss,cross128\n";
 for(int i=1;i<argc;i++)run(argv[i],400000,2400000);
}
