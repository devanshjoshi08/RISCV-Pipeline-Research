#include "range.hh"
#include "../../frontier/cross/v2.hh"
#include <zlib.h>
#include <unordered_map>
#include <map>
#include <bit>
#include <iostream>
#include <iomanip>
#include <string>
#include <array>
#include <algorithm>
using namespace std;
using namespace watch;
using U=uint64_t;
using B=unsigned char;
struct Shadow {array<int,64>last{};array<B,64>value{};U known=0;};
struct Data {
   U pc=0,addr=0;int from=0,width=0;U changed=0;
   array<B,64>bytes{};
   bool direct=false;
};
int main(int argc,char**argv){
   assert(argc==5);int warm=atoi(argv[3]),n=1000000;
   vector<Stage>t(n);vector<Data>ld(n),st(n);
   bool dry=string(argv[2])=="-";
   if(!dry){gzFile f=gzopen(argv[2],"rb");assert(f);
   assert(gzread(f,t.data(),n*sizeof(Stage))==n*sizeof(Stage));gzclose(f);}
   v2::Stream stream(argv[1]);
   auto outfile=getenv("WATCH_EMIT");
   auto emit=outfile?fopen(outfile,"wb"):nullptr;
   if(outfile)assert(emit);
   int reg[256]{};
   map<string,long long> s;
   unordered_map<U,Shadow> mem;
   int sold=0,clash=0;
   struct Probe{int i,j;bool early,raw;};vector<Probe> probes;
   for(int i=0;i<n;i++){
      auto&r=stream.next();auto& x=t[i];
      auto read=r.address(0),write=r.address(4);int width=r.size(0),store=r.size(4);
      if(read){
         auto&z=ld[i];z.pc=r.pc();z.addr=read;z.width=width;
         z.direct=!write&&!r.bytes[8]&&r.bytes[10]&&!r.bytes[11]&&r.bytes[10]!=25;
         std::memcpy(z.bytes.data(),r.bytes+128,width);
         array<int,64>w{};array<U,64>mask{};int count=0;
         for(int k=0;k<width;k++){
            U a=read+k;auto& h=mem[a>>6];int b=a&63;
            if(h.known&(1ULL<<b))s["memoryMismatch"]+=h.value[b]!=z.bytes[k];
            h.value[b]=z.bytes[k];h.known|=1ULL<<b;
            int j=h.last[b];
            if(j&&i-j<=1024){
               int q=0;while(q<count&&w[q]!=j)q++;
               if(q==count)w[count++]=j;
               mask[q]|=1ULL<<(a-st[j].addr);
            }
         }
         if(i>=warm){
            if(!dry)assert(x.exec&&x.done&&x.done>x.exec);
            s["load"]++;s["issued"]+=x.issue!=0;s["young"]+=count>0;
            bool affected=false,early=false,used=false,transfer=false,touched=false,tEarly=false,tUsed=false,tRaw=false,changed=false,directChanged=false;
            bool allDiff=true,anyUntracked=false,orderedEarly=false,near=false,far=false;
            for(int k=0;k<count;k++){
               int j=w[k];auto&o=st[j];auto&u=t[j];
               allDiff&=o.addr!=read;
               if(o.addr==read&&o.width>=width)continue;
               affected=true;
               early|=x.done<u.exec;used|=x.use&&x.use<u.exec;
               int h=o.from;
               if(emit){
                  unsigned edge[4]={unsigned(i),unsigned(j),unsigned(h),unsigned(bool(o.changed&mask[k]))};
                  assert(fwrite(edge,sizeof edge,1,emit)==1);
               }
               if(!h||(!dry&&h<warm)){anyUntracked=true;continue;}
               transfer=true;auto&y=t[h];
               if(!dry)assert(y.done&&y.done<=u.exec);
               bool diff=bool(o.changed&mask[k]);touched|=diff;
               tEarly|=x.done<y.done;tUsed|=x.use&&x.use<y.done;
               tRaw|=x.use&&x.use<y.deliver;
               changed|=diff&&x.use&&x.use<y.done;
               directChanged|=diff&&x.use&&x.use<y.deliver;
               orderedEarly|=diff&&x.use&&x.use<=y.deliver;
               near|=i-h<=64;far|=i-h<=64&&diff;
               if(diff&&x.use&&x.use<=y.deliver&&sold<8){
                  cerr<<argv[4]<<" causality "<<h<<" "<<j<<" "<<i<<" "<<x.child<<" src "<<hex<<ld[h].pc<<" store "<<o.pc<<" load "<<z.pc<<dec
                      <<" widths "<<o.width<<" "<<width<<" ticks "<<y.deliver<<" "<<y.done<<" "<<u.exec<<" "<<x.issue<<" "<<x.deliver<<" "<<x.done<<" "<<x.use<<endl;sold++;
               }
            }
            s["shape"]+=affected;s["different"]+=allDiff&&affected;
            s["doneBeforeStore"]+=early;s["useBeforeStore"]+=used;s["useBeforeStoreUntracked"]+=used&&anyUntracked;
            s["transfer"]+=transfer;s["knownChange"]+=touched;
            s["doneBeforeSource"]+=tEarly;s["useBeforeSource"]+=tUsed;s["useBeforeData"]+=tRaw;
            s["useBeforeChangedSource"]+=changed;s["useBeforeChangedData"]+=directChanged;
            s["useEarlierStage"]+=orderedEarly;s["transfer64"]+=near;s["change64"]+=far;
            s["crossHitUseChanged"]+=directChanged&&x.source==3&&!x.own;
            if(x.source==3&&!x.own&&x.leader<unsigned(n))probes.push_back({i,count?w[0]:0,early,tRaw});
         }
      }
      if(write){
         auto&z=st[i];z.pc=r.pc();z.addr=write;z.width=store;memcpy(z.bytes.data(),r.bytes+384,store);
         for(int k=0;k<store;k++){
            U a=write+k;auto&h=mem[a>>6];int b=a&63;
            if((h.known&(1ULL<<b))&&h.value[b]!=z.bytes[k])z.changed|=1ULL<<k;
            h.known|=1ULL<<b;h.value[b]=z.bytes[k];h.last[b]=i;
         }
         if(!read&&!r.bytes[8]&&!r.bytes[10]&&!r.bytes[11]){
            bool conflict=false;
            for(int k=12;k<16;k++)if(int name=r.bytes[k];name&&name!=26&&name!=25){
               int h=reg[name];if(!h||!ld[h].direct||ld[h].width!=store)continue;
               if(memcmp(ld[h].bytes.data(),z.bytes.data(),store))continue;
               if(z.from&&z.from!=h)conflict=true;z.from=h;
            }
            if(conflict)z.from=0;
         }
      }
      for(int k=10;k<=11;k++)if(r.bytes[k])reg[r.bytes[k]]=i;
   }
   for(auto probe:probes){
       auto [i,j,early,tRaw]=probe;auto&x=t[i];auto&z=ld[i];auto&o=ld[x.leader];
       U lo=max(z.addr,o.addr),hi=min(z.addr+z.width,o.addr+o.width);
       bool conflict=false;
       for(U a=lo;a<hi;a++)conflict|=z.bytes[a-z.addr]!=o.bytes[a-o.addr];
       s["clash"]+=conflict;s["clashEarly"]+=conflict&&early;s["clashUse"]+=conflict&&tRaw;
       if(conflict&&clash<12){
          int h=st[j].from;
          cerr<<argv[4]<<" disagreement "<<x.leader<<" "<<h<<" "<<j<<" "<<i<<" "<<x.child<<" st "<<st[j].width<<" ticks "
              <<t[x.leader].deliver<<" "<<t[h].deliver<<" "<<t[h].done<<" "<<t[j].exec<<" "<<x.deliver<<" "<<x.done<<" "<<x.use<<endl;clash++;
       }
   }
   if(emit)assert(!fclose(emit));
   const char* fields[]={"load","issued","memoryMismatch","young","shape","different","doneBeforeStore","useBeforeStore","useBeforeStoreUntracked","transfer","knownChange","doneBeforeSource","useBeforeSource","useBeforeData","useBeforeChangedSource","useBeforeChangedData","crossHitUseChanged","clash","clashEarly","clashUse","useEarlierStage","transfer64","change64"};
   cout<<argv[4];for(auto k:fields)cout<<","<<s[k];cout<<endl;
}
