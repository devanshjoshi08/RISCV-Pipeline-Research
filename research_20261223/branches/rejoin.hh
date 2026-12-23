#pragma once
#include "macro.h"
namespace joins {
struct Op {
 u64 pc;
 u8 src[8],dst[8],ns,nd;
 Type kind;
 bool load,store,taken,bad;
};
struct Raw{u64 pc;unsigned fetch,execute,macro,flags;};
static_assert(sizeof(Raw)==24);
inline vector<Op> ops;
inline Macro capture(Input&in){
    auto ptr=in.bytes.data()+in.pos;auto e=in.next();
    Op m{};m.pc=e.pc;m.kind=e.type;m.taken=e.taken;
    if(in.width){
      assert(in.width==512);
      for(int i=10;i<12;i++)if(ptr[i]&&ptr[i]!=26)m.dst[m.nd++]=ptr[i];
      for(int i=12;i<16;i++)if(ptr[i]&&ptr[i]!=26)m.src[m.ns++]=ptr[i];
      for(int i=16;i<32;i++)m.store|=bool(ptr[i]);
      for(int i=32;i<64;i++)m.load|=bool(ptr[i]);
    }else{
      m.store=ptr[8]==2;m.load=ptr[8]==1;
      int n=9;
      if(m.load||m.store)n+=10+int(m.store);
      if(m.kind!=NONE)n+=1+8*e.taken;
      m.ns=ptr[n++];assert(m.ns<=8);for(int i=0;i<m.ns;i++)m.src[i]=ptr[n++];
      m.nd=ptr[n++];assert(m.nd==e.nout);for(int i=0;i<m.nd;i++)m.dst[i]=ptr[n++];
    }
    ops.push_back(m);return e;
}
struct Tally {
 long n=0,old=0,immediate=0,loop=0,free=0,ctrl=0,share=0,ctrlfree=0;
 long almost=0,near=0,broad=0,zero=0,stores=0,reads=0,unread=0,clean=0;
 long noctrl=0,single=0,dormant=0,noload=0,flat=0,checked=0,noarm=0;
 void dump(){
    for(long x:{n,old,immediate,loop,free,ctrl,share,ctrlfree,almost,near,broad,zero,stores,reads,unread,clean,noctrl,single,dormant,noload,flat,checked,noarm})printf(",%ld",x);
 }
};
constexpr int H[]={4,8,16,32,64,96},M=6;
struct Last{int seen[2]={-1,-1};};
struct Site{long n=0,zero=0,clean=0,ctrl=0,defer=0;};
inline void sample(const char*name,int first){
   const char *path=getenv("PIP");
   if(path){
      ifstream f(path,ios::binary);Raw r{};
      for(int i=0;i<int(ops.size());i++)if(ops[i].kind==COND){
         assert(f.read((char*)&r,sizeof(r)));
         assert(r.pc==ops[i].pc&&r.macro==i+1&&(r.flags&1)==ops[i].taken);
         ops[i].bad=(r.flags^(r.flags>>1))&1;
      }
      assert(f.peek()==EOF);
   }
   int n=ops.size();unordered_map<u64,Last> last;map<pair<u64,bool>,Site> sites;
   Tally rows[2][M]{};
   for(int i=0;i<n;i++){
      if(i>=160){
         auto&m=ops[i-160];if(m.kind==COND)last[m.pc].seen[m.taken]=i-160;
      }
      auto&e=ops[i];if(i<first||e.kind!=COND||!e.bad)continue;
      bool y=e.taken;auto&z=sites[{e.pc,y}];z.n++;
      auto add=[&](long Tally::*ptr){for(int j=0;j<M;j++)rows[y][j].*ptr+=1;};
      add(&Tally::n);int a=last[e.pc].seen[!y];
      if(a<0||i+17>=n)continue;
      add(&Tally::old);int match=-1;bool recursive=false;
      int near=INT_MAX;
      for(int d=0;d<=64;d++){
         auto&t=ops[a+1+d];
         if(t.pc==ops[i+1].pc){
            match=d;break;
         }
         if(t.pc==e.pc){recursive=true;break;}
         if(near==0)continue;
         for(int p=1;p<=16&&p<near;p++)if(t.pc==ops[i+1+p].pc){near=p;break;}
      }
      if(match==-1){
         if(near<=2)add(&Tally::almost);
         if(near<=4)add(&Tally::near);
         if(near<=16)add(&Tally::broad);
         if(recursive)add(&Tally::loop);
         continue;
      }
      add(&Tally::immediate);
      if(match==0){add(&Tally::noarm);continue;}
      bool hasctl=false,safe=true,store=false,load=false,cond=false;
      std::array<bool,256> named{};int count=0;
      for(int k=0;k<match;k++){
         auto&t=ops[a+1+k];
         hasctl|=t.kind!=NONE;cond|=t.kind==COND;
         safe&=t.kind==NONE||t.kind==COND||t.kind==JMP;
         store|=t.store;load|=t.load;
         for(int l=0;l<t.nd;l++)if(!named[t.dst[l]]){named[t.dst[l]]=true;count++;}
      }
      if(!safe)continue;
      add(&Tally::free);z.zero++;
      if(hasctl)add(&Tally::ctrl);
      bool prior=true;
      for(int j=0;j<4;j++)prior&=ops[a+1+match+j].pc==ops[i+1+j].pc;
      if(prior)add(&Tally::share);
      if(!cond)add(&Tally::ctrlfree);
      for(int j=0;j<M;j++){
         int w=H[j];if(i+w>=n)continue;
         auto&r=rows[y][j];bool focus=w==16;auto live=named;int q=count;
         bool hazard=false,suffixread=false,suffixctrl=false;
         for(int l=1;l<=w;l++){
             auto&t=ops[i+l];
             for(int h=0;h<t.ns;h++)hazard|=live[t.src[h]];
             for(int h=0;h<t.nd;h++)if(live[t.dst[h]]){live[t.dst[h]]=false;q--;}
             suffixread|=t.load;suffixctrl|=t.kind!=NONE;
         }
         r.zero++;r.stores+=store;r.reads+=hazard;
         if(hazard)continue;
         r.unread++;z.defer+=focus;
         if(store&&suffixread)continue;
         r.checked++;
         if(store)continue;
         r.clean++;z.clean+=focus;
         r.noctrl+=!hasctl;r.single+=q<=1;r.dormant+=q==0;
         r.noload+=!load;r.flat+=!suffixctrl;
         z.ctrl+=focus&&hasctl;
      }
   }
   for(int y=0;y<2;y++)for(int j=0;j<M;j++){
       printf("REJOIN,%s,%d,%d",name,y,H[j]);rows[y][j].dump();printf("\n");
   }
   FILE* out=fopen(getenv("SITE"),"a");assert(out);
   for(auto&[k,z]:sites)if(z.zero)fprintf(out,"%s,0x%llx,%d,%ld,%ld,%ld,%ld,%ld\n",name,(unsigned long long)k.first,k.second,z.n,z.zero,z.clean,z.ctrl,z.defer);
   fclose(out);
}
}
