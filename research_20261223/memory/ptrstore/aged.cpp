#include "../v2reader.h"
#include <iostream>
#include <unordered_map>
#include <map>
#include <tuple>
using namespace std;
using U=u64;
template<int bits,int ways>
struct Cache{
 vector<array<U,ways>> sets;
 Cache():sets(1<<bits){}
 bool access(U line){
   auto &s=sets[line&((1<<bits)-1)];U t=line+1;
   for(auto& x:s){swap(x,t);if(t==line+1)return true;if(!t)return false;}
   return false;
 }
};
struct Stream{
 U ea=0,step=0;
 bool update(U a){
    bool stride=ea&&a-ea==step&&step;
    step=a-ea;ea=a;return stride;
 }
};
struct Producer{
 U pc=0;int at=0;
};
struct Word{
 U addr=0,val=0,pc=0;int at=0,w=0;
};
struct Via{
 Word s;
 Producer l;
 int old=0;
};
struct Rule{
 U v=0,a=0,base=0;
 int k=-1;bool seen=false;
 bool incoming(U b,U t){
    bool predicted=k>0&&base+b*k==t;
    if(seen&&v!=b){
      k=-1;
      for(int x=1;x<=64;x*=2)if((b-v)*x==t-a){k=x;base=t-b*x;break;}
    }
    seen=true;v=b;a=t;return predicted;
 }
};
struct Count{
 long long demand=0,cold=0,load=0,store=0,both=0,storeOnly=0,alone=0,near=0,index=0,train=0,novel=0,coldTrain=0,coldNovel=0;
 void dump()const{
   cout<<demand<<","<<cold<<","<<load<<","<<store<<","<<both<<","<<storeOnly<<","<<alone<<","<<near<<","<<index<<","<<train<<","<<novel<<","<<coldTrain<<","<<coldNovel;
 }
};
struct Probe{
 Cache<6,12> l1;
 Cache<11,8> l2;
 unordered_map<U,Producer> lp,sp;
 struct Offer{U value;Producer p;bool store;};
 array<vector<Offer>,32> delay{};
 map<tuple<int,U,U>,long long> top;
 bool verbose=false;
 unordered_map<U,int> lastAccess,lastValue;
 unordered_map<U,Stream> stream;
 unordered_map<U,Word> stores;
 map<tuple<U,U,U>,Rule> rule;
 array<Via,256> reg{};
 Count counts[3];
 int warm;
 long long ld=0,st=0,lv=0,sv=0,linked=0;
 Probe(int w):warm(w){}
 static U value(const u8*p,int size){U v=0;memcpy(&v,p,size);return v;}
 static bool pointer(U v){return v>=4096&&v<(1ULL<<48);}
 static auto at(const auto&table,U key){
   auto i=table.find(key);
   return i==table.end()?typename remove_reference_t<decltype(table)>::mapped_type{}:i->second;
 }
 static bool soon(int n,int at,int prior){return at>prior&&n-at>=32&&n-at<=8192;}
 void record(int n,U pc,const u8*p,int w,bool store){
   if(n>warm)(store?st:ld)++;
   for(int j=0;j+8<=w;j+=8){
     auto v=value(p+j,8);if(!pointer(v))continue;
     if(n>warm)(store?sv:lv)++;
     delay[n%32].push_back({v,{pc,n},store});
   }
   if(!store)for(int j=0;j+4<=w;j+=4){
       lastValue[value(p+j,4)]=n;
       if(j%8==0&&j+8<=w)lastValue[value(p+j,8)]=n;
   }
 }
 void touch(int n,U ea,int w,bool isLoad,const V2&r,int source){
   bool stride=isLoad&&stream[r.pc].update(ea);
   auto lo=ea>>6,hi=(ea+w-1)>>6;
   for(U line=lo;line<=hi;line++){
      bool a=!l1.access(line),b=a&&!l2.access(line);
      int& last=lastAccess[line];
      if(isLoad&&line==lo){
         bool index=false,train=false,novel=false;
         for(int j=0;j<4;j++){
            auto x=reg[r.src[j]];
            if(!x.l.at||n-x.l.at>16||!x.s.at)continue;
            auto &c=rule[{x.s.pc,x.l.pc,r.pc}];
            bool match=c.incoming(x.s.val,ea);
            if(soon(n,x.s.at,last)){
               index=true;train|=match;
               novel|=match&&(!x.old||x.old<=last||x.old<n-8192);
            }
         }
         if(n>warm){
           bool load=soon(n,at(lp,line).at,last),store=soon(n,at(sp,line).at,last);
           bool priorNeighbor=soon(n,at(lp,line-1).at,last)||soon(n,at(lp,line+1).at,last);
           bool near=soon(n,at(sp,line-1).at,last)||soon(n,at(sp,line+1).at,last);
           if(verbose&&a&&store&&!load&&!stride&&!priorNeighbor)top[{b?2:1,at(sp,line).pc,r.pc}]++;
           auto add=[&](Count&c){
             c.demand++;c.cold+=!stride;c.load+=load;c.store+=store;c.both+=load&&store;
             c.storeOnly+=store&&!load;c.alone+=store&&!load&&!stride&&!priorNeighbor;
             c.near+=(store||near)&&!load&&!priorNeighbor&&!stride;
             c.index+=index;c.train+=train;c.novel+=novel;
             c.coldTrain+=train&&!stride;c.coldNovel+=novel&&!stride;
           };
           add(counts[0]);if(a)add(counts[1]);if(b)add(counts[2]);
         }
      }
      last=n;
   }
   (void)source;
 }
 void step(int n,const V2&r){
   auto& bucket=delay[n%32];
   for(auto &x:bucket)(x.store?sp:lp)[x.value>>6]=x.p;
   bucket.clear();
   Via result{};
   for(int k=0;k<4&&r.ld[k];k++){
     int w=r.lsize[k];U a=r.ld[k];
     touch(n,a,w,true,r,k);
     if(!k&&!r.br&&!r.sto[0]&&!r.ld[1]&&r.dst[0]>=3&&r.dst[0]<=18&&!r.dst[1]&&!r.type&&(w==4||w==8)){
       auto s=at(stores,a>>2);auto v=value(r.lval[k],w);
       if(w==8&&s.at!=at(stores,(a+4)>>2).at)s={};
       if(s.at&&s.addr==a&&s.w==w&&s.val==v){
         if(n>warm)linked++;
         result={s,{r.pc,n},at(lastValue,v)};
       }
     }
     record(n,r.pc,r.lval[k],w,false);
   }
   for(int k=0;k<2&&r.sto[k];k++){
      int w=r.ssize[k];U a=r.sto[k];
      touch(n,a,w,false,r,k);record(n,r.pc,r.sval[k],w,true);
      for(U z=a>>2;z<=(a+w-1)>>2;z++)stores.erase(z);
      if((w==4||w==8)&&a%w==0)for(int j=0;j<w;j+=4)stores[(a+j)>>2]={a,value(r.sval[k],w),r.pc,n,w};
   }
   for(auto name:r.dst)if(name)reg[name]={};
   if(r.dst[0])reg[r.dst[0]]=result;
 }
};
int main(int argc,char**argv){
 int total=atoi(argv[1]),warm=atoi(argv[2]);require(warm>=8192&&warm<total,"warmup");
 cout<<"trace,macros,loads,stores,pointer_reads,pointer_writes,linked,depth,demand,nostride,load,store,both,storeOnly,alone,near,index,fit,newfit,nsfit,nsnew\n";
 for(int k=3;k<argc;k++){
    string f=argv[k];Probe p(warm);p.verbose=getenv("TOP");V2Reader r(f);
    int got=r.scan(total,[&](int n,const V2&a){p.step(n,a);});
    require(got==total,"short");f=f.substr(f.rfind('/')+1);
    for(int j=0;j<3;j++){
      cout<<f<<","<<total-warm<<","<<p.ld<<","<<p.st<<","<<p.lv<<","<<p.sv<<","<<p.linked<<","<<j<<",";
      p.counts[j].dump();cout<<"\n";
    }cout.flush();
    for(auto [key,count]:p.top){auto [depth,src,tgt]=key;cerr<<f<<","<<depth<<","<<hex<<src<<","<<tgt<<dec<<","<<count<<"\n";}
 }
}
