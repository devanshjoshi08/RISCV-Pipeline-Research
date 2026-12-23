#include "../cbp.h"
#include <iostream>
#include <unordered_map>
#include <map>
using namespace std;
struct Sample {
   u64 pc=0,ea=0,expected=0,repl=0,seen=0;
   int n=0;
};
struct Check {
   int total=0,oldKnown=0,oldVerified=0,force=0,same=0,newValue=0,oldValue=0,other=0;
   int strong=0,strongNew=0,strongOld=0,strongOther=0,late=0;
};
struct Test {
   int n=0,unaligned=0,same30=0,changed30=0;
   Check checks[2]{};
};
struct CellByte{
  int n=0;
  u8 v=0;
};
struct Pending{
  Sample s{};
  u64 before=0,known=0;
  int used=0;
};
static void execute(const string& name,const string&path,int end){
 Reader r(path);Inst a,next,prev;
 u64 reg[66]{};int last[66]{};last[65]=1;
 unordered_map<u64,CellByte> memory;
 unordered_map<u64,Pending> events;
 map<u64,Test> totals;
 u64 target=0;
 require(r.next(next),"empty");
 for(int n=1;n<=end;n++){
    a=next;if(n!=end)require(r.next(next),"eof");else next={};
    if(!(a.pc>>63)){
      if(target){memory.clear();events.clear();fill(begin(last),std::end(last),0);last[65]=1;}
      target=0;prev={};continue;
    }
    if(target&&target!=a.pc){memory.clear();events.clear();fill(begin(last),std::end(last),0);last[65]=1;prev={};}
    target=a.branch()?a.target:a.pc+4;
    if(a.type==0&&!a.nin&&!a.nout&&prev.type==0&&prev.nin==1&&prev.nout==1&&prev.dst[0]==30&&
       next.pc==a.pc+4&&next.type==0&&next.nin==1&&next.src[0]==30&&next.nout==1&&next.dst[0]==0&&
       last[0]&&last[2]&&last[30]){
       auto& t=totals[a.pc];t.n++;
       Sample s{a.pc,reg[0],reg[30],reg[2],next.value[0],n};
       if(s.ea&3)t.unaligned++;
       else {
          t.same30+=s.expected==s.seen;
          t.changed30+=s.expected!=s.seen;
          Pending z;z.s=s;
          for(int k=0;k<8;k++){
             auto it=memory.find(s.ea+k);
             if(it!=memory.end()){z.known|=UCHAR_MAX*1ULL<<(k*8);z.before|=u64(it->second.v)<<(k*8);}
             memory.erase(s.ea+k);
          }
          events.erase(s.ea-4);events.erase(s.ea+4);
          if(getenv("SPLIT")&&s.pc==0xffff000008206428ULL){
            // Intervening low-32 operation. Preserve an older upper-half forecast.
            auto it=events.find(s.ea);
            if(it!=events.end()&&it->second.s.pc==0xffff0000083df08cULL)z=it->second,z.used|=1;
          }
          events[s.ea]=z;
          if(getenv("DETAIL"))cerr<<name<<","<<n<<","<<hex<<a.pc<<","<<s.ea<<","<<s.expected<<","<<s.repl<<","<<s.seen<<","<<z.before<<","<<z.known<<dec<<endl;
       }
    }
    if(a.scalar()){
       u64 q=a.ea&~3ULL;
       for(u64 key:{q,q-4}){
        auto it=events.find(key);if(it==events.end())continue;
        Pending&z=it->second;auto s=z.s;
        if(a.ea<s.ea||a.ea+a.size>s.ea+8)continue;
        int pos=a.ea-s.ea;
        for(int half=0;half<2;half++){
          int lo=max(4*half,pos),hi=min(4*(half+1),pos+a.size);
          if(lo>=hi||(z.used&(1<<half)))continue;
          z.used|=1<<half;
          auto& c=totals[s.pc].checks[half];
          u64 m=mask(hi-lo)<<(lo*8);
          u64 result=a.value[a.first()]<<(pos*8);
          bool known=(z.known&m)==m,old=known&&((z.before^s.seen)&m)==0;
          bool change=(s.seen^s.repl)&m;
          bool hit=(result&m)==(s.repl&m),stay=(result&m)==(s.seen&m);
          bool eligible=!((s.expected^s.seen)&mask(4+4*half));
          bool distinct=eligible&&change;
          c.total++;c.oldKnown+=known;c.oldVerified+=old;c.force+=distinct;c.same+=!change;
          c.newValue+=distinct&&hit;c.oldValue+=distinct&&stay;c.other+=distinct&&!stay&&!hit;
          bool strict=distinct&&old;
          c.strong+=strict;c.strongNew+=strict&&hit;c.strongOld+=strict&&stay;c.strongOther+=strict&&!stay&&!hit;
          c.late+=(n-s.n>512);
        }
        if(z.used==3)events.erase(it);
       }
    }
    if(a.store()){
       u64 base=a.ea&~3ULL;
       for(u64 k=base-4;k<a.ea+a.size;k+=4)events.erase(k);
       for(int j=0;j<a.size;j++)memory.erase(a.ea+j);
    }
    if(a.scalar()){
      for(int j=0;j<a.size;j++)memory[a.ea+j]={n,u8(a.value[a.first()]>>(j*8))};
    }else if(a.store()&&a.ndata()>=1&&a.ndata()<=2&&a.size%a.ndata()==0&&a.size/a.ndata()<=8&&(!a.upd||a.base!=255)){
       int w=a.size/a.ndata();
       for(int h=0;h<a.ndata();h++){
          int src=a.src[a.nin-h-1];if(!last[src]||(src>=32&&src!=65))continue;
          for(int j=0;j<w;j++)memory[a.ea+h*w+j]={n,u8(reg[src]>>(8*j))};
       }
    }
    for(int j=0;j<a.nout;j++)if(a.dst[j]!=65){reg[a.dst[j]]=a.value[j];last[a.dst[j]]=n;}
    prev=a;
 }
 for(auto& [pc,t]:totals)for(int h=0;h<2;h++){
    auto& c=t.checks[h];
    cout<<name<<","<<hex<<pc<<dec<<","<<h;
    for(auto x:{t.n,t.unaligned,t.same30,t.changed30,c.total,c.oldKnown,c.oldVerified,c.force,c.same,c.newValue,c.oldValue,c.other,c.strong,c.strongNew,c.strongOld,c.strongOther,c.late})cout<<","<<x;
    cout<<endl;
 }
}
int main(int argc,char**argv){
 cout<<"trace,pc,half,n,unaligned,same30,changed30,total,oldknown,oldvalid,test,equal,new,old,other,strong,strongnew,strongold,strongother,far"<<endl;
 for(int a=1;a<argc;a+=3)execute(argv[a],argv[a+1],stoi(argv[a+2]));
}
