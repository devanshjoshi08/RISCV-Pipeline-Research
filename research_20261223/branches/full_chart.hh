#pragma once
// Collect all matching historical contexts before each actual prediction miss.
// Exact raw symbol and phist comparison. Retrospective only.
namespace aliascheck {
struct Event{
 u64 pc;
 uint32_t p,s;
 uint32_t key[NHIST];
 bool wrong,y;
 int hit;
};
inline vector<Event> v;
inline vector<uint8_t> codes;
inline uint8_t blind[1000];
inline uint32_t slot=0;
enum Flag{SEEN=1,RAW=2,PATH=4,BLIND=8,SPLIT=16,MOVED=32,TAG=64,MULTI=128,ALT=256,PATHALT=512,CROSS=1024};
struct Counts{
 long n=0,seen=0,raw=0,path=0,blind=0,split=0,moved=0,tag=0,multi=0,alt=0,pathalt=0,cross=0,strict=0;
 void step(unsigned f){
   n++;seen+=!!(f&SEEN);raw+=!!(f&RAW);path+=!!(f&PATH);
   blind+=!!(f&BLIND);split+=!!(f&SPLIT);moved+=!!(f&MOVED);tag+=!!(f&TAG);
   multi+=!!(f&MULTI);alt+=!!(f&ALT);pathalt+=!!(f&PATHALT);cross+=!!(f&CROSS);
   strict+=!!(f&BLIND)&&!(f&RAW);
 }
 void emit(const char*name,int rank){
   fprintf(stderr,"\nEXACTCHART,%s,%d",name,rank);
   for(long x:{n,seen,raw,path,blind,split,moved,tag,multi,alt,pathalt,cross,strict})fprintf(stderr,",%ld",x);
   fprintf(stderr,"\n");
 }
};
struct Key{
 size_t operator()(unsigned i)const noexcept{
   return scramble(v[i].pc^(u64(v[i].key[slot])<<33));
 }
 bool operator()(unsigned i,unsigned j)const noexcept{
   return v[i].pc==v[j].pc&&v[i].key[slot]==v[j].key[slot];
 }
};
struct Cell{vector<unsigned> group[2];};
struct Chart{
 int errors=0;
 void init(int n){
   v.reserve(n);codes.reserve(n+1000);codes.resize(1000);
   for(unsigned i=0;i<5000;i++){
      unsigned t=(1u<<(i%13))^(1u<<(1+i%14));t^=t>>14;t^=t>>12;
      if(i%23>=10&&!(t&16383))blind[i/5]|=1u<<(i%5);
   }
 }
 void push(u64 pc,bool y,u64 next){
   u64 b=pc>>2;codes.push_back((b^(b>>2)^(b>>4)^(next>>1)^y)&31);
 }
 void observe(const cbp_hist_t&h,u64 pc,bool y,bool err,bool roi){
   Event e{pc,unsigned(h.phist),(unsigned)codes.size(),{},err&&roi,y,HitBank};
   for(int j=0;j<NHIST;j++){assert(m[j+1]%5==0);e.key[j]=((GI[j+1]/ASSOC)<<14)|GTAG[j+1];}
   errors+=e.wrong;v.push_back(e);
 }
 static unsigned diff(const Event&a,const Event&b,unsigned mask,int n){
   assert(a.s>b.s);
   bool path=!!((a.p^b.p)&mask),alone=true;
   if(!memcmp(codes.data()+a.s-n,codes.data()+b.s-n,n))return path?PATH:RAW;
   unsigned f=0,g=0;
   for(int k=0;k<n;k++){
      unsigned d=codes[a.s-1-k]^codes[b.s-1-k];
      alone&=!(d&~blind[k]);
      for(;d;d&=d-1){
         unsigned z=5*k+__builtin_ctz(d);
         f^=1u<<(z%23);g^=1u<<(z%14);
      }
   }
   unsigned t=(((g<<6)|(g>>8))&16383)^g;t<<=1;
   t^=t>>14;t^=t>>12;
   bool changed=!!(((f>>10)^(f>>20))&1023);
   bool moved=!!((f^(f>>13))&1023);
   if(path)return PATHALT|(changed?CROSS:0);
   if(!alone)return MULTI|(changed?ALT:0);
   assert(!(f&1023));
   return BLIND|(changed?SPLIT:0)|(moved?MOVED:0)|((t&16383)?TAG:0);
 }
 void dump(const char*name,int mode){
   vector<unsigned> all(v.size()),up(v.size()),prov(v.size());
   for(slot=0;slot<NHIST;slot++){
      int n=m[slot+1]/5;
      unsigned mask=(1u<<min(27,5*n))-1;
      unordered_map<unsigned,Cell,Key,Key> cells;cells.reserve(errors);
      for(unsigned i=0;i<v.size();i++)if(v[i].wrong)cells.try_emplace(i);
      Counts count;
      for(unsigned i=0;i<v.size();i++){
         auto it=cells.find(i);if(it==cells.end())continue;
         auto&e=v[i];auto&c=it->second;
         if(e.wrong){
           unsigned f=0;
           for(auto j:c.group[!e.y])f|=SEEN|diff(e,v[j],mask,n);
           count.step(f);all[i]|=f;
           if(slot+1==e.hit)prov[i]=f;
           if(slot+1>e.hit)up[i]|=f;
         }
         auto&g=c.group[e.y];bool found=false;
         for(unsigned j:g){
           if(((v[j].p^e.p)&mask)==0&&!memcmp(codes.data()+e.s-n,codes.data()+v[j].s-n,n)){found=true;break;}
         }
         if(!found)g.push_back(i);
      }
      assert(count.n==errors);
      count.emit(name,slot+1);
   }
   Counts x,y,z;
   for(unsigned i=0;i<v.size();i++)if(v[i].wrong){
      x.step(all[i]);y.step(up[i]);if(v[i].hit)z.step(prov[i]);
   }
   x.emit(name,0);y.emit(name,30);z.emit(name,29);
 }
};
inline Chart chart;
}
