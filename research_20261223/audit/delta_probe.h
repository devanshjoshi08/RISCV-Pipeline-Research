// Branch delta diagnostic. Everything below "predict" consumes the simulator's
// documented callbacks. Base predictions are changed only when LIVE is set.
#pragma once
#include "sim_common_structs.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <map>
#include <memory>
#include <unordered_map>
#include <vector>
namespace bdp {
using U=uint64_t;
using I=int64_t;
constexpr int size=4096;
inline U opt(const char*s,U d=0){return std::getenv(s)?strtoull(std::getenv(s),nullptr,0):d;}
inline U entries=opt("DELTA_SIZE"),lag=opt("DELTA_LAG",1),live=opt("DELTA_LIVE"),liveview=opt("DELTA_VIEW");
inline U lowpc=opt("DELTA_PC"),source_mode=opt("SOURCE_MODE");
enum Variant {OLD,UNIT,LINEAR,BOUNDED,NEAR,EXIT,SIGN,SELECT,NUM};
enum Stage {EXEC,RET,STAGES};
inline int sign(I x){return x>0?2:x<0?0:1;}
inline I mag(I x){return x<0?-x:x;}
inline void adjust(int &v,bool yes){v=std::clamp(v+(yes?1:-1),-7,7);}
struct Delta {
 U x=0,y=0,writer=0;
 unsigned kind=0,r1=0,r2=0;
 I value() const {
   // Only values whose modular separation fits a signed 32-bit word.
   U v=x-y;
   if(v<=0x7fffffffu)return I(v);
   if(U(0)-v<=0x7fffffffu)return -I(U(0)-v);
   return I(1)<<34;
 }
 bool known()const{return kind!=0&&mag(value())<(I(1)<<33);}
 bool same(const Delta&v)const{return kind==v.kind&&r1==v.r1&&r2==v.r2&&writer==v.writer;}
 bool operator==(const Delta&z)const{return same(z)&&x==z.x&&y==z.y;}
};
struct Cell {
 bool ready=false;
 U value=0;
 Delta delta{};
};
using P=std::shared_ptr<Cell>;
inline std::array<P,66> ren{};
inline std::array<Cell,66> arch{};
inline std::array<std::pair<int,P>,16> old_ren{};
inline std::array<std::pair<int,Cell>,16> old_arch{};
inline int nren=0,narch=0;
inline bool scalar(unsigned r){return r<32||r==65;}
inline Cell zero(){return Cell{true,0,{}};}
inline Cell read(P p){return p?*p:Cell{};}
inline Delta decode_delta(U pc,const DecodeInfo& d,const Cell&a,const Cell&b){
  auto &s=d.src_reg_info;
  if(is_cond_br(d.insn_class)&&s.size()==1){
     if(s[0]==64&&a.ready)return a.delta;
     if(scalar(s[0])&&a.ready)return {a.value,0,pc,1,unsigned(s[0]),65};
  }
  if(d.insn_class==InstClass::aluInstClass&&d.dst_reg_info==64&&a.ready){
     if(s.size()==2&&scalar(s[0])&&scalar(s[1])&&b.ready)
         return {a.value,b.value,pc,2,unsigned(s[0]),unsigned(s[1])};
     if(s.size()==1&&scalar(s[0]))
         return {a.value,0,pc,3,unsigned(s[0]),65};
  }
  return {};
}
struct Guess {
 bool valid=false,taken=false;
};
struct Est {
 std::array<Guess,NUM> guess{};
 bool ready=false,match=false,stable=false;
 U dist=0;
 I future=0;
 int relation=0;
};
struct Dynamic {
 U seq=0,pc=0,macro=0,ordinal=0,gen=0;
 bool allocated=false,conditional=false,base=false,idiom=false,under=false;
 unsigned piece=0;
 P a,b,d;
 Delta observed;
 std::array<Est,STAGES> guess{};
};
struct Version {Delta delta{};U n=0;};
struct Hist {
 Version latest{},previous{};
 int orient=0,clue[3]{},utility=0;
};
struct Row {
 U pc=0,gen=0,n=0;
 std::array<Hist,STAGES> h{};
};
struct Pending {
 U when,pc,gen,n;
 Delta d;
 bool taken,base;
 Guess learning;
};
inline std::array<Dynamic,size> pool;
inline std::array<std::deque<Pending>,STAGES> queue;
inline std::unordered_map<U,Row> rows;
inline std::vector<Row> bounded(entries);
inline U macro=0,latestseq=0,gens=0,confirmed=0,missing=0,mismatch=0,completions=0,earliest=0,dropped=0;
inline bool idiom=false,under=false,known_alt=false;
inline Row* find(U pc,bool create){
 if(!entries){
    auto it=rows.find(pc);
    if(it!=rows.end())return &it->second;
    if(!create)return nullptr;
    auto &r=rows[pc];r.pc=pc;r.gen=++gens;return &r;
 }
 auto &r=bounded[((pc>>2)^(pc>>12)^(pc>>21))%entries];
 if(r.pc!=pc){
    if(!create)return nullptr;
    r={};r.pc=pc;r.gen=++gens;
 }
 return &r;
}
inline Est predict_from(const Hist&h,U n){
 Est a;
 auto &f=h.latest;auto &p=h.previous;
 if(!f.n||!f.delta.known()||n<=f.n)return a;
 if(source_mode&&f.delta.kind!=source_mode)return a;
 a.ready=true;a.dist=n-f.n;a.relation=h.orient;
 I x=f.delta.value();I dist=I(a.dist);
 // The trainer learns polarity from previous observations of equality.
 auto test=[&](Variant v,I expected,bool enabled){
    if(enabled&&mag(h.orient)>=5)a.guess[v]={true,(expected==0)==(h.orient>0)};
 };
 test(OLD,x,true);
 test(UNIT,mag(x)-dist,x!=0&&mag(x)<=256&&dist<=32);
 if(!p.n||!p.delta.known()||!p.delta.same(f.delta)||p.n>=f.n)return a;
 a.match=true;
 I y=p.delta.value(),span=I(f.n-p.n),step=x-y;
 if(span>256||dist>1024||step%span!=0)return a;
 step/=span;
 if(step==0||mag(step)>4096)return a;
 a.future=x+step*dist;a.stable=true;
 test(LINEAR,a.future,true);
 bool approaching=mag(x)<mag(y)&&x!=0&&sign(x)==sign(y);
 bool small=approaching&&span==1&&dist<=32&&mag(step)<=16&&mag(x)<=4095;
 bool single=small&&mag(step)==1&&(f.delta.x==p.delta.x||f.delta.y==p.delta.y);
 test(BOUNDED,a.future,small);
 test(NEAR,a.future,single&&mag(a.future)<=3);
 test(EXIT,a.future,single&&a.future==0);
 int bias=h.clue[sign(a.future)];
 if(small&&mag(bias)>=4)a.guess[SIGN]={true,bias>0};
 if(h.utility>=2)a.guess[SELECT]=a.guess[BOUNDED];
 return a;
}
inline void learn(int stage,const Pending&p){
 Row *r=find(p.pc,false);if(!r||p.gen!=r->gen){dropped++;return;}
 auto &h=r->h[stage];
 if(p.d.known()){
    adjust(h.orient,(p.d.value()==0)==p.taken);
    adjust(h.clue[sign(p.d.value())],p.taken);
 }
 if(p.learning.valid&&p.learning.taken!=p.base)adjust(h.utility,p.learning.taken==p.taken);
 if(p.n>h.latest.n){h.previous=h.latest;h.latest={p.d,p.n};}
 else if(p.n>h.previous.n)h.previous={p.d,p.n};
}
inline void advance(U cycle){
 for(int i=0;i<STAGES;i++){
   auto &q=queue[i];
   while(!q.empty()&&q.front().when<=cycle){learn(i,q.front());q.pop_front();}
 }
}
inline void fetch(U seq,unsigned piece,U pc,U cycle){
 if(seq!=latestseq++)std::abort();
 advance(cycle);
 if(!piece)macro++;
 auto &q=pool[seq%size];if(q.allocated)std::abort();
 q=Dynamic{};q.seq=seq;q.pc=pc;q.macro=macro;q.allocated=true;q.piece=piece;
}
inline Dynamic& get(U seq){auto &q=pool[seq%size];if(!q.allocated||q.seq!=seq)std::abort();return q;}
inline void decode(U seq,const DecodeInfo&d){
 auto &q=get(seq);
 if(!q.piece)nren=0;
 auto src=[&](size_t k)->P{
   if(k>=d.src_reg_info.size())return nullptr;
   int r=int(d.src_reg_info[k]);if(r<0||r>65)std::abort();
   if(r==65){static P z=std::make_shared<Cell>(zero());return z;}
   for(int k=0;k<nren;k++)if(old_ren[k].first==r)return old_ren[k].second;
   return ren[r];
 };
 q.a=src(0);q.b=src(1);
 if(d.dst_reg_info&&*d.dst_reg_info!=65){
    int dreg=int(*d.dst_reg_info);
    if(dreg<0||dreg>64||nren==16)std::abort();
    old_ren[nren++]={dreg,ren[dreg]};
    q.d=std::make_shared<Cell>();ren[dreg]=q.d;
 }
}
inline bool predict(U seq,U pc,bool base){
 auto &q=get(seq);if(q.pc!=pc||q.conditional)std::abort();
 auto &r=*find(pc,true);
 q.gen=r.gen;q.ordinal=++r.n;q.base=base;q.conditional=true;
 q.idiom=idiom;q.under=known_alt?under:base;
 known_alt=idiom=false;
 for(int i=0;i<STAGES;i++)q.guess[i]=predict_from(r.h[i],q.ordinal);
 if(live>0&&live<=NUM&&liveview<STAGES&&(!lowpc||lowpc==pc)){
   const auto &v=q.guess[liveview].guess[live-1];if(v.valid)return v.taken;
 }
 return base;
}
struct Count {U n=0,saved=0,lost=0;};
struct Stats {
 U n=0,base=0,served=0,tracked=0,alternative=0,alternative_errors=0;
 U available=0,paired=0,stable=0,near=0,many=0,maxdist=0;
 U completed=0,valid=0,flags2=0,dzero=0,dfit=0,signfit=0,known=0;
 std::array<Count,NUM> outcome{};
 void score(const Dynamic&q,int stage,bool issued,bool actual){
    n++;base+=q.base!=actual;served+=issued!=actual;
    tracked+=q.idiom;alternative+=q.under!=q.base;alternative_errors+=q.under!=actual;
    const auto &s=q.guess[stage];available+=s.ready;paired+=s.match;stable+=s.stable;
    near+=s.ready&&s.dist==1;many+=s.ready&&s.dist>32;maxdist=std::max(maxdist,s.dist);
    for(unsigned j=0;j<NUM;++j){
       auto &a=outcome[j];auto v=s.guess[j];
       if(v.valid){a.n++;if(v.taken!=q.base){if(v.taken==actual)a.saved++;else a.lost++;}}
    }
 }
 void check(const Dynamic&q,int stage,const Delta&d){
    completed++;valid+=d.known();flags2+=d.kind==2;
    if(d.known()){
      dzero+=d.value()==0;auto &s=q.guess[stage];
      if(s.stable){known++;dfit+=s.future==d.value();signfit+=sign(s.future)==sign(d.value());}
    }
 }
 void print(U pc,int stage)const{
   std::printf("\nBDELT %llu %d",(unsigned long long)pc,stage);
   for(auto v:{n,base,served,tracked,alternative,alternative_errors,available,paired,stable,near,many,maxdist,completed,valid,flags2,dzero,dfit,signfit,known})std::printf(" %llu",(unsigned long long)v);
   for(auto &x:outcome)for(auto v:{x.n,x.saved,x.lost})std::printf(" %llu",(unsigned long long)v);
   std::puts("");
 }
};
inline std::map<U,std::array<Stats,STAGES>> counters;
inline void score(U seq,bool issued,bool actual){
 auto &q=get(seq);if(q.macro<=400000)return;
 for(int s=0;s<STAGES;s++){counters[0][s].score(q,s,issued,actual);counters[q.pc][s].score(q,s,issued,actual);}
}
inline void note(Dynamic&q,int stage,U cycle,bool taken,const Delta&d){
 if(!q.conditional)std::abort();
 auto &pending=queue[stage];
 if(!pending.empty()&&pending.back().when>cycle+lag)std::abort();
 pending.push_back({cycle+lag,q.pc,q.gen,q.ordinal,d,taken,q.base,q.guess[stage].guess[BOUNDED]});
 if(q.macro>400000){counters[0][stage].check(q,stage,d);counters[q.pc][stage].check(q,stage,d);}
}
inline void execute(U seq,const ExecuteInfo&e,U cycle){
 auto &q=get(seq);auto &d=e.dec_info;
 auto result=decode_delta(q.pc,d,read(q.a),read(q.b));
 if(q.d){
   if(q.d->ready||!e.dst_reg_value)std::abort();
   *q.d={true,*e.dst_reg_value,result};
 }
 if(is_cond_br(d.insn_class)){
   q.observed=result;note(q,EXEC,cycle,e.taken.value(),result);
 }
}
inline void retire(U seq,const ExecuteInfo&e,U cycle){
 auto &q=get(seq);auto &d=e.dec_info;
 if(!q.piece)narch=0;
 auto src=[&](unsigned k)->Cell{
    if(k>=d.src_reg_info.size())return {};
    int r=int(d.src_reg_info[k]);if(r==65)return zero();
    for(int i=0;i<narch;i++)if(old_arch[i].first==r)return old_arch[i].second;
    return arch[r];
 };
 auto result=decode_delta(q.pc,d,src(0),src(1));
 if(d.dst_reg_info&&*d.dst_reg_info!=65){
    if(narch==16||!e.dst_reg_value)std::abort();
    int r=int(*d.dst_reg_info);old_arch[narch++]={r,arch[r]};
    arch[r]={true,*e.dst_reg_value,result};
 }
 if(is_cond_br(d.insn_class)){
   if(result.known()&&q.observed.known()){confirmed++;mismatch+=!(result==q.observed);}
   if(result.known()&&!q.observed.known())missing++;
   note(q,RET,cycle,e.taken.value(),result);
 }
 q=Dynamic{};
}
inline void report(U cycles){
 if(macro!=2400000||mismatch)std::abort();
 std::printf("\nDBASE %llu %llu %llu %llu %llu\n",(unsigned long long)cycles,(unsigned long long)confirmed,(unsigned long long)missing,(unsigned long long)mismatch,(unsigned long long)dropped);
 for(auto &[pc,v]:counters){
   bool keep=pc==0||pc==0xffffdfdf0814ull||pc==0xfffff21fcc78ull;
   for(auto &s:v)for(auto &n:s.outcome)keep|=n.saved+n.lost>=8;
   if(keep)for(int s=0;s<STAGES;s++)v[s].print(pc,s);
 }
}
}
