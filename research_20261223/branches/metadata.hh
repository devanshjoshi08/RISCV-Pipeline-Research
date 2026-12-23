#pragma once
// Included after the pinned NG globals. A conservative allocation barrier
// is represented in software by a global generation. Equality is equivalent
// to one dirty bit per live branch, set upon any intervening installation.
namespace tickets {
static_assert(NHIST==28&&NBANK==28&&TBITS==14&&LOGG==10&&ASSOC==2);
constexpr int span=(1<<LOGG)*ASSOC;
struct Saved {
  unsigned bank[2],slot[2],tag4;
  unsigned long epoch;
  bool dirty=false;
};
inline unsigned long epoch=0;
inline bool retire=false,fast=false,mis=false,watch=false;
inline int mode=0;
inline Saved ticket{};
inline unsigned long replayed=0,stale=0,ambiguous=0,late=0,overlap=0,none=0,solo=0,hit2=0,weak=0,tagwrites=0;
inline unsigned long digest=0;
inline std::deque<Saved> q;
inline void capture(){
  Saved s{{unsigned(HitBank),unsigned(AltBank)},{0,0},GTAG[4],epoch};
  if(HitBank)s.slot[0]=(GGI[HitAssoc][HitBank]+HitAssoc)%span;
  if(AltBank)s.slot[1]=(GGI[AltAssoc][AltBank]+AltAssoc)%span;
  q.push_back(s);
}
inline void install(){
   epoch++;tagwrites+=watch;
   for(auto& t:q)t.dirty=true;
}
inline void begin(bool bad,bool roi){
  mis=bad;watch=roi;retire=true;fast=false;
  ticket=q.front();q.pop_front();
  assert(ticket.dirty==(epoch!=ticket.epoch));
}
inline void finish(){
  retire=false;
  if(watch&&!fast){replayed++;overlap+=mis;}
  unsigned meta=(((HitBank*29u+AltBank)*29u+HCpredBank)*4u+TAGECONF)*4u+HCCONF;
  unsigned flags=LongestMatchPred+2*alttaken+4*HCpred+8*predTSC+16*tage_pred+32*predSC;
  digest=scramble(digest^((u64(meta)<<39)|(u64(flags)<<33)|unsigned(Seed)));
}
inline unsigned long final_digest(){
   u64 h=digest;
   for(int i=0;i<span*NBANK;i++){
      const auto &t=gtable[1][i];h=scramble(h^(t.tag*32+unsigned(t.u)*8+(t.ctr&7)));
   }
   for(int i=0;i<(1<<LOGB);i++)h=scramble(h^(unsigned(btable[i].pred)*8+btable[i].hyst));
   return h;
}
inline bool owns(int i,int j){
   for(int k:{0,1})if(unsigned(i)==ticket.bank[k]&&unsigned(j)==ticket.slot[k]%ASSOC)return true;
   return false;
}
inline bool attempt(uint64_t PC,uint64_t path){
   if(!retire||!mode)return false;
   if(ticket.dirty){stale+=watch;return false;}
   BANK1=(PC^(PC>>4)^(path&((1<<m[1])-1)))%NBANK;
   BI=PC&((1<<LOGB)-1);
   // Poison non-ticket rows to catch any unexpected use.
   for(int i=1;i<=NHIST;i++){
      GI[i]=GTAG[i]=0x7fffffff;
      for(int j=0;j<ASSOC;j++)GGI[j][i]=0x7fffffff;
   }
   GTAG[4]=ticket.tag4;
   int nweak=0;
   for(int k:{0,1})if(ticket.bank[k]){
       unsigned b=ticket.bank[k],base=((BANK1+b)%NBANK)*span;
       unsigned j=ticket.slot[k]%ASSOC,loc=base+ticket.slot[k];
       GGI[j][b]=loc-j;
       nweak+=abs(2*gtable[b][loc].ctr+1)==1;
   }
   // Both weak means the HC provider may come from a lower table
   // or the other way of the alternate bank. Do a fresh full search.
   if(nweak==2){ambiguous+=watch;return false;}
   if(watch){
     none+=!ticket.bank[0];solo+=ticket.bank[0]&&!ticket.bank[1];
     hit2+=bool(ticket.bank[1]);weak+=nweak==1;
   }
   return true;
}
}
