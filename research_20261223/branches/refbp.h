#pragma once
#include "macro.h"
#include "ref.h"
// Analysis only. Correct-path-only labels, FIFO resolution after a configurable
// number of instructions, drained on a base misprediction. Conditional target
// class learned only from earlier TAKEN instances. No lookup maps are proposed
// as hardware. Use target direction only for IMLI reset in the repair mode.
struct Reference{
 struct Feedback{int n;u64 pc,next;bool taken,pred;};
 deque<Feedback> pending;
 unordered_map<u64,bool> backward;
 CBP2016_TAGE_SC_L &bp=cbp2016_tage_sc_l;
 int delay=0; bool repair=true;int shifts=0;
 long resets=0,saturated=0;
 explicit Reference(int d,bool fix=true,int sh=0):delay(d),repair(fix),shifts(sh){bp.setup();}
 void drain(int n){
  while(!pending.empty()&&pending.front().n+delay<=n){
    auto f=pending.front();
    bp.update(f.n,0,f.pc,f.taken,f.pred,f.next);
    pending.pop_front();
  }
 }
 struct Guess{bool pred;int confidence;int sum;int hit=0,alt=0,threshold=0,imli=0;bool tage=false,alternate=false;};
 Guess at(const Macro&a,int n,int flush_pred=-1){
  return decide(a,n,[&](Guess g){return flush_pred<0?g.pred:bool(flush_pred);},false);
 }
 template<class F> Guess decide(const Macro&a,int n,F choose,bool use_selected=true){
  assert(a.type!=NONE);
  drain(n);
  u64 pc=a.pc<<shifts, next=a.target<<shifts;
  if(a.type!=COND){bp.TrackOtherInst(pc,(a.type==ICALL||a.type==RET||a.type==IJMP)?2:0,true,true,next);return {true,0,0};}
  bool p=bp.predict(n,0,pc);
  auto g=Guess{p,bp.HighConf?2:bp.LowConf?0:1,LSUM,bp.HitBank,bp.AltBank,bp.THRES,int(bp.active_hist.IMLIcount),bp.tage_pred,bp.alttaken};
  bool final=choose(g),hist=use_selected?final:p;
  if(a.taken)backward[pc]=next<pc;
  u64 synthetic=next;
  if(repair&&!a.taken&&backward[pc]){synthetic=pc-1;resets++;}
  saturated+=bp.active_hist.IMLIcount==255;
  bp.history_update(n,0,pc,1,hist,a.taken,synthetic);
  pending.push_back({n,pc,next,a.taken,hist});
  if(final!=a.taken)drain(INT_MAX-delay);
  return g;
 }
 ~Reference(){drain(INT_MAX-delay);assert(bp.pred_time_histories.empty());bp.terminate();}
};
