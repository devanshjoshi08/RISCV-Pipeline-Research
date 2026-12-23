// Matched-schedule feature interventions. Ground-truth SIMD fields are used
// only to define the diagnostic alternate encodings, never for the base BP.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <unordered_map>
namespace fprobe {
using W=uint64_t;
using S=uint16_t;
constexpr int H=4096,M=4096;
enum Mode {BASE,ACTUAL,DATA,ONE,TWO,BEFORE_DECODE,BEFORE_EXEC,DONE,PRIOR,HISTORY,LAST};
struct Width { W pc=0;int w=0; };
struct Macro {
 W pc=0,n=0,decode=~W{0},first=~W{0},done=~W{0};
 int delivered=0,raw=0,one=0,two=0,prior=0,seen=0;
 bool vector=false;
};
struct Prediction {
 W seq=0,pc=0;
 std::array<S,LAST> bits{};
 std::array<bool,LAST> flag{};
 bool alternate_decode=false,alternate_exec=false,alternate_done=false,valid=false,base=false;
};
struct Entry {S tag=0;int8_t c=0;bool valid=false;};
struct Pending {W when,seq;bool outcome;};
struct Count {
 W n=0,errors=0;
 std::array<W,LAST> saved{},lost{};
 std::array<W,3> rawonly{},controlonly{};
 void add(Prediction &p,bool taken){
   bool wrong=p.base!=taken;n++;errors+=wrong;
   for(int k=0;k<LAST;k++)if(p.flag[k]){if(wrong)saved[k]++;else lost[k]++;}
   std::array<bool,3> adv{p.alternate_decode,p.alternate_exec,p.alternate_done};
   for(int j=0;j<3;j++)if(adv[j]!=p.flag[DATA]){
     if(p.flag[DATA]==wrong)rawonly[j]++;else controlonly[j]++;
   }
 }
 void print(W pc){
   std::printf("\nFPROBE %llu %llu %llu",(unsigned long long)pc,(unsigned long long)n,(unsigned long long)errors);
   for(int i=0;i<LAST;i++)std::printf(" %llu %llu",(unsigned long long)saved[i],(unsigned long long)lost[i]);
   for(int i=0;i<3;i++)std::printf(" %llu %llu",(unsigned long long)rawonly[i],(unsigned long long)controlonly[i]);
   std::printf("\n");
 }
};
inline Count total;
inline std::unordered_map<W,Count> pcs;
inline std::array<Width,H> widths{};
inline std::array<Macro,M> macros{};
inline std::array<W,M> owners{};
inline std::array<Prediction,M> predictions{};
inline std::array<std::array<Entry,H>,LAST> tables{};
inline std::deque<Pending> updates;
inline std::deque<W> complete;
inline W ordinal=0,latest=0;
inline S history=0,actualbits=0,beforebits=0;
inline int policy=0;
inline W hash(W pc,S hist,bool base){
 W x=(pc>>2)^(pc>>26)^(pc>>50)^(base?0x5bd1e9:0);
 return (x^hist^(W(hist)<<7)^(W(hist)>>5))&0xffffff;
}
inline int where(W pc){return ((pc>>2)^(pc>>14))&(H-1);}
inline void enqueue_macro(W n,W pc,int delivered,int outputs,int lanes,int hi,bool split,int crack){
 if(n!=ordinal+1)std::abort();
 auto &m=macros[n%M];
 m=Macro{};m.n=n;m.pc=pc;m.delivered=delivered;m.vector=lanes!=0;policy=crack;
 m.one=lanes?outputs:delivered;
 m.two=m.one+(split?lanes:0);
 m.raw=m.one+hi;m.prior=m.two;
 int expected=crack==0?m.raw:(crack==1?m.one:m.two);
 if(delivered!=expected||std::min(m.raw,m.one)<=0||std::max(m.raw,m.two)>16)std::abort();
}
inline void train(Pending a){
 auto &q=predictions[a.seq%M];if(!q.valid||q.seq!=a.seq)std::abort();
 for(int k=0;k<LAST;k++){
   W key=hash(q.pc,q.bits[k],q.base);
   auto &e=tables[k][key&(H-1)];
   if(!e.valid||e.tag!=(key>>12))e=Entry{S(key>>12),0,true};
   e.c=std::clamp<int>(e.c+(q.base!=a.outcome?1:-1),-4,3);
 }
 q.valid=false;
}
inline void fetch(W seq,unsigned piece,W pc,W cycle){
 if(seq!=latest++)std::abort();
 while(!updates.empty()&&updates.front().when<cycle){train(updates.front());updates.pop_front();}
 while(!complete.empty()&&macros[complete.front()%M].done<cycle){
   auto &m=macros[complete.front()%M];if(m.n!=complete.front())std::abort();
   widths[where(m.pc)]={m.pc,m.raw};complete.pop_front();
 }
 if(!piece){
   ++ordinal;auto &m=macros[ordinal%M];
   if(m.pc!=pc||m.n!=ordinal)std::abort();
   auto &w=widths[where(pc)];
   if(m.vector&&w.pc==pc)m.prior=w.w;
 }
 owners[seq%M]=ordinal;
 beforebits=actualbits;actualbits=S((actualbits<<1)|(piece!=0));
}
inline void decode(W seq,W cycle){
 auto &m=macros[owners[seq%M]%M];if(m.n!=owners[seq%M])std::abort();
 m.decode=std::min(m.decode,cycle);
}
inline void execute(W seq,W cycle,bool conditional,bool taken){
 auto &m=macros[owners[seq%M]%M];if(m.n!=owners[seq%M])std::abort();
 m.first=std::min(m.first,cycle);
 if(++m.seen==m.delivered){m.done=cycle;if(m.vector)complete.push_back(m.n);}
 if(conditional)updates.push_back({cycle,seq,taken});
}
inline bool fire(int k,W pc,S bits,bool base){
 W key=hash(pc,bits,base);auto &e=tables[k][key&(H-1)];
 return e.valid&&e.tag==(key>>12)&&e.c==3;
}
inline void observe(W seq,W pc,W cycle,bool base,bool actual){
 auto &q=predictions[seq%M];if(q.valid)std::abort();
 q=Prediction{};q.valid=true;q.pc=pc;q.seq=seq;q.base=base;
 std::array<unsigned,LAST> len{};
 for(W d=1;d<=16&&d<ordinal;d++){
   const auto &m=macros[(ordinal-d)%M];
   if(m.n!=ordinal-d)std::abort();
   std::array<int,LAST> width{0,m.delivered,m.raw,m.one,m.two,m.decode<=cycle?m.raw:m.two,
     m.first<cycle?m.raw:m.two,m.done<cycle?m.raw:m.two,m.done<cycle?m.raw:m.prior,0};
   for(int k=ACTUAL;k<HISTORY;k++){
      if(len[k]>=16)continue;
      int w=width[k];
      q.bits[k]|=S(((1u<<(w-1))-1)<<len[k]);len[k]+=w;
   }
 }
 q.bits[HISTORY]=history;history=S((history<<1)|actual);
 if(q.bits[ACTUAL]!=beforebits)std::abort();
 if((policy==0&&q.bits[ACTUAL]!=q.bits[DATA])||(policy==2&&q.bits[ACTUAL]!=q.bits[TWO]))std::abort();
 for(int k=0;k<LAST;k++)q.flag[k]=fire(k,pc,q.bits[k],base);
 q.alternate_decode=fire(DATA,pc,q.bits[BEFORE_DECODE],base);
 q.alternate_exec=fire(DATA,pc,q.bits[BEFORE_EXEC],base);
 q.alternate_done=fire(DATA,pc,q.bits[DONE],base);
 if(ordinal>400000){total.add(q,actual);pcs[pc].add(q,actual);}
}
inline void report(){
 if(ordinal!=2400000)std::abort();
 total.print(0);
 for(auto &x:pcs){
   auto &a=x.second;
   if(a.saved[DATA]+a.lost[DATA]+a.rawonly[1]+a.controlonly[1]>=8)a.print(x.first);
 }
}
}
