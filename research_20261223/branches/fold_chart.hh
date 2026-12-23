#pragma once
// Retrospective alias diagnostic. The true current label selects prior same
// and opposite dictionaries only for classification, not for any decision.
namespace aliascheck {
struct Last{
 u64 pc=0;unsigned key=0,fold=0,path=0;int stamp=0;
};
struct Report{
 long count=0,wrong=0,same=0,sameblind=0,opp=0,doubleton=0,identical=0,path=0,blind=0,direct=0,moved=0,other=0;
 long opp_err=0,blind_err=0,correctable=0,missing=0,miss_err=0;
 void emit(const char*name,int mode,int k){
   fprintf(stderr,"\nCHART,%s,%d,%d",name,mode,k);
   for(long v:{count,wrong,same,sameblind,opp,doubleton,identical,path,blind,direct,moved,other,opp_err,blind_err,correctable,missing,miss_err})fprintf(stderr,",%ld",v);
   fprintf(stderr,"\n");
 }
 void score(unsigned a,bool err){
   count++;wrong+=err;
   same+=!!(a&SAME);sameblind+=!!(a&SAMEBLIND);opp+=!!(a&OPP);
   doubleton+=!!(a&SAME)&&!!(a&OPP);identical+=!!(a&EXACT);
   path+=!!(a&PATH);blind+=!!(a&BLIND);direct+=!!(a&DIRECT);
   moved+=!!(a&MOVED);other+=!!(a&OTHER);
   opp_err+=err&&!!(a&OPP);blind_err+=err&&!!(a&BLIND);
   correctable+=err&&!!(a&DIRECT);
   missing+=!!(a&MISSING);miss_err+=err&&!!(a&MISSING);
 }
 enum{SAME=1,SAMEBLIND=2,OPP=4,EXACT=8,PATH=16,BLIND=32,DIRECT=64,MOVED=128,OTHER=256,MISSING=512};
};
inline uint8_t masks[1024];
inline unsigned masked_fold(unsigned j){
 auto t=(1u<<(j%13))^(1u<<(1+(j%14)));
 t^=t>>14;t^=t>>12;
 return (t&16383)|((j%23<10)?16384:0);
}
struct Chart{
 vector<Last> table;
 vector<uint8_t> codes;
 int front=1000;
 Report section[33];
 static constexpr int bits=15,extent=1<<bits;
 void init(int n){
    table.resize(2*NHIST*extent);codes.resize(n+1001);
    for(unsigned b=0;b<5000;b++)if(!masked_fold(b))masks[b/5]|=1u<<(b%5);
 }
 void push(u64 pc,bool y,u64 next){
   u64 b=pc>>2;
   codes[front++]=(b^(b>>2)^(b>>4)^(next>>1)^y)&31;
 }
 bool only_blind(int prior,int steps){
   for(int k=0;k<steps;k++){
      auto dx=codes[front-1-k]^codes[prior-1-k];
      if(dx&~masks[k])return false;
   }
   return true;
 }
 void observe(const cbp_hist_t&h,u64 pc,bool y,bool err,bool roi){
   using R=Report;
   unsigned any=0,provider=0,up=0,first=0;
   for(int b=1;b<=NHIST;b++){
      assert(m[b]%5==0);
      int len=m[b]/5;
      unsigned p=h.phist&((1u<<min(m[b],27))-1);
      unsigned k=((GI[b]/ASSOC)<<14)|GTAG[b];unsigned f=h.ch_i[b].comp;
      unsigned hash=scramble(pc^(u64(k)<<30))&(extent-1);
      auto&hist=table[2*((b-1)*extent+hash)];
      unsigned a=0;
      for(int j=0;j<2;j++){
         auto&t=(&hist)[y^j];
         if(!roi||!t.stamp)continue;
         if(t.pc!=pc||t.key!=k){a|=R::MISSING;continue;}
         bool delta=memcmp(codes.data()+front-len,codes.data()+t.stamp-len,len);
         bool sole=delta&&only_blind(t.stamp,len);
         if(!j){a|=R::SAME;if(sole&&p==t.path)a|=R::SAMEBLIND;continue;}
         a|=R::OPP;
         unsigned d=t.fold^f;
         if(!delta)a|=(p==t.path)?R::EXACT:R::PATH;
         else if(sole&&p==t.path){
            a|=R::BLIND;
            if(((d>>10)^(d>>20))&1023)a|=R::DIRECT;
            if(((d>>13)^d)&1023)a|=R::MOVED;
         }else a|=R::OTHER;
      }
      (&hist)[y]={pc,k,f,p,front};
      if(!roi)continue;
      section[b].score(a,err);
      any|=a;if(b==HitBank)provider=a;if(b>HitBank)up|=a;
      if(b<=4)first|=a;
   }
   if(!roi)return;
   section[0].score(any,err);
   if(HitBank)section[29].score(provider,err);
   section[30].score(up,err);section[31].score(first,err);
   if(!HitBank)section[32].score(any,err);
 }
 void dump(const char*name,int mode){
   for(int j=0;j<=32;j++)section[j].emit(name,mode,j);
 }
};
inline Chart chart;
}
