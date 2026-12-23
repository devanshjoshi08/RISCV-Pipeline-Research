#pragma once
// Minimum suffix discriminating repeated recent contexts, using fixed-lag
// counters updated along the resolution stream. Counters are never read on
// the prediction path. The optional full TAGE input consumes encoded bits in
// original history order; conditional-only policies need no history snapshots.
namespace enforce{
constexpr int G=13;
constexpr int representative[]={2,6,9,11,13,15,17,19,21,24,26,28,32};
constexpr int lengths[]={6,12,26,37,54,78,112,161,232,335,482,695,1444};
enum Mode{BASE,C32,C32Y,C32PC,C32PCY,C8,C64,Y32,Y32Y,E32,E64,E128,E64Y,EVERY,C16Y,C8Y,MAXMODE};
constexpr int highest=MAXMODE-1;
inline u64 mask=0;
inline int mode=0,ordinal=0,tries=0,banned=0,selected=0,prior=0,affected=0;
inline int hits=0,replaced=0,trained=0;
inline bool measured=false;
inline int threshold(){return 32;}
inline void deny(int j){
 int i=representative[j];
 mask|=u64(1)<<i;if(i&1)mask|=u64(1)<<(i+1);
}
struct Counts{
 u8 len[129]{};
 u8 bits[256]{};
 unsigned n=0;
 void feed(bool b,int maxlag,int stride){
    for(int k=stride;k<=maxlag;k+=stride){
       if(n>=unsigned(k)&&b==bits[(n-k)&255])len[k]=min(112,int(len[k])+1);
       else len[k]=0;
    }
    bits[n++&255]=b;
    if(n<512)for(int k=stride;k<=maxlag;k+=stride){
      unsigned q=0;while(q<112&&q+k<n&&bits[(n-1-q)&255]==bits[(n-1-q-k)&255])q++;
      assert(q==len[k]);
    }
 }
};
inline Counts state;
struct Event{unsigned end=0;bool label=false;u8 tag=0;};
inline array<Event,64> recent{};
inline int prev=0;
inline void observe(u64 pc,bool dir,const int*index,const unsigned*tag,const bool*active,const array<uint8_t,4096>&gh,u64 path,int pos){
 measured=erng::stamp>=erng::start;mask=0;
 if(mode==BASE)return;
 bool encoded=mode>=E32&&mode<=EVERY;
 bool by_pc=mode==C32PC||mode==C32PCY;
 bool by_y=mode==C32Y||mode==C32PCY||mode==Y32Y||mode==E64Y||mode==C16Y||mode==C8Y;
 bool direct=mode==Y32||mode==Y32Y;
 int count=mode==C8||mode==C8Y?8:mode==C16Y?16:mode==C64?64:32;
 int window=encoded?(mode==E32?32:mode==E128?128:64):count*(direct?1:2);
 if(encoded){
   assert(pos<prev||(!ordinal&&pos==prev));
   if(!ordinal){state.n=256;fill(begin(state.len),end(state.len),u8(112));}
   // Consume only before the current conditional; the current bit itself
   // first enters at the next ordered update. Long gaps discard stale entries.
   if(prev-pos>4096){state=Counts{};ordinal=0;prev=pos;}
   for(int j=prev-1;j>=pos;j--)state.feed(gh[j&4095],window,1);
   prev=pos;
 }
 u8 id=uint8_t(pc^(pc>>8)^(pc>>16));
 int best=0;
 if(mode==EVERY){
   for(int k=1;k<=window;k++)best=max(best,int(state.len[k]));
 }else for(int k=1;k<=min(count,ordinal);k++){
   auto&r=recent[(ordinal-k)&63];int lag=state.n-r.end;
   if(lag>window)break;
   if((by_y&&r.label==dir)||(by_pc&&r.tag!=id))continue;
   assert(lag>=1);
   best=max(best,int(state.len[lag])*(direct?2:1));
 }
 for(int j=0;j<G;j++)if(lengths[j]<=best)deny(j);
 recent[ordinal++&63]={state.n,dir,id};
 if(!encoded){
   unsigned y=direct?dir:unsigned(pc^(pc>>2)^dir);
   state.feed(y&1,window,direct?1:2);
   if(!direct)state.feed((y>>1)&1,window,2);
 }
}
inline void enter(){if(measured){tries++;affected+=mask!=0;}}
inline bool allow(int i){
 bool avoid=(mask>>i)&1;
 if(measured)banned+=avoid;
 return !avoid;
}
inline void placed(int i){
 if(measured){selected++;prior+=i;}
}
}
