#pragma once
// Include before the predictor. This is a passive 28-bank demand study.
// Count negative lookups which can be elided with an exact history proof,
// independent of counter changes. An allocation invalidates proof of absence.
namespace rr {
constexpr int N=28,M=64;
inline vector<int> sym;
inline int stamp,when[N],calls;
inline void write(int bank){
  assert(bank>=0&&bank<N);
  when[bank]=++stamp;
}
inline void shift(int bits){sym.push_back(bits&31);}
struct Last{
  u64 pc=0;int packet=0,step=0,stamp=0,provider=0,alt=0,phist=0,ordinal=0;
  int row[N+1]{},tag[N+1]{};
};
inline Last direct[M];
inline unordered_map<u64,Last> full;
struct Stats{
 long long n=0,nohit=0,any=0,fresh=0,recent=0,full=0,repeat=0,negative=0,ideal=0,exact=0,epochs=0,phys=0,small=0,alt=0,one=0,four=0,pass=0,first=0,repeats=0,b16=0,b8=0,b4=0,b2=0;
} out;
inline void record(u64 pc,int packet,int phist,int hit,int alt,int bank1,const unsigned*row,const unsigned*tag,const int*m,bool roi){
  calls++;
  int step=sym.size();auto&prev=full[pc];auto&dm=direct[scramble(pc)&(M-1)];
  if(roi){
   auto&s=out;s.n++;s.nohit+=!hit;
   if(prev.pc){
     s.any++;s.fresh+=prev.stamp==stamp;
     int d=step-prev.step;bool recent=d<=32&&packet-prev.packet>=2;
     s.recent+=recent;
     int j=step,k=prev.step,common=0;
     while(k&&common<5000){
       int diff=sym[--j]^sym[--k];
       if(diff){common+=countl_zero(unsigned(diff))-27;break;}
       common+=5;
     }
     int path=(phist^prev.phist);
     if(path)common=min(common,countr_zero(unsigned(path)));
     int depth=0,keys=0,all=0;
     bool occupied=dm.pc==pc;
     s.repeat+=recent&&occupied;
     for(int b=1;b<=N;b++){
        bool same=tag[b]==prev.tag[b]&&row[b]==prev.row[b];
        if(same)keys++;
        bool prefix=m[b]<=common;
        if(prefix){assert(same);depth=b;}
        bool unchanged=prev.stamp>=when[(bank1+b)%N];
        if(same&&b>prev.provider&&unchanged)all++;
        if(!prefix)continue;
        s.negative+=b>prev.provider;
        if(unchanged&&b>prev.provider)s.exact++;
        if(!recent||!occupied||!unchanged)continue;
        if(b>prev.alt&&b!=prev.provider)s.alt++;
        if(b<=prev.provider)continue;
        s.phys++;
        if(prev.stamp!=stamp)continue;
        s.epochs++;
        s.b16+=d<=16;s.b8+=d<=8;s.b4+=d<=4;s.b2+=d<=2;
        s.first+=b<=8;
        s.pass+=b>14;
        s.one+=calls-prev.ordinal<=1;
        s.four+=calls-prev.ordinal<=4;
        s.small+=calls-prev.ordinal<=16;
     }
     s.full+=keys;s.ideal+=all;
     s.repeats+=recent&&occupied&&depth==N&&prev.stamp==stamp;
   }
  }
  prev.pc=dm.pc=pc;prev.packet=packet;prev.phist=phist;prev.step=step;prev.stamp=stamp;
  prev.provider=hit;prev.alt=alt;prev.ordinal=calls;
  for(int b=1;b<=N;b++){prev.row[b]=row[b];prev.tag[b]=tag[b];}
}
inline void dump(const char*name,int mode){
 auto&s=out;
 fprintf(stderr,"\nREUSE,%s,%d",name,mode);
 for(auto v:{s.n,s.nohit,s.any,s.fresh,s.recent,s.repeat,s.full,s.negative,s.ideal,s.exact,s.epochs,s.phys,s.small,s.alt,s.one,s.four,s.pass,s.first,s.repeats,s.b16,s.b8,s.b4,s.b2})fprintf(stderr,",%lld",v);
 fprintf(stderr,"\n");
}
}
