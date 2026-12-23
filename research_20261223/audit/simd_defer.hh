#pragma once
namespace holdback {
struct State {
 using U=uint64_t;
 struct Slot { U latest=0,peak=0;bool valid=false; };
 Slot slots[RFSIZE]{};
 unsigned touched[RFSIZE]{},active=0;
 unsigned mode=window_audit::env("HOLD");
 U uops=0,multi=0,aliases=0,mixed=0,repeat=0,shorter=0,saved=0,peaklag=0,changed=0;
 bool detailed=false;
 // mode 0 direct, 1 defer last, 2 direct max, 3 defer max
 void start(unsigned piece){
   assert(mode<=3);
   if(piece==0)assert(!active);
   detailed=window_audit::macros>=400000;
   ++uops;
   if(detailed&&piece)++multi;
 }
 template<typename Instr>
 void check(Instr* inst,U*rf,U ready){
   if(!active||!detailed)return;
   auto simulated=ready;bool conflict=false;
   for(auto* s : {&inst->A,&inst->B,&inst->C}){
     if(!s->valid||s->log_reg==RFZERO)continue;
     auto d=s->log_reg;assert(d<RFSIZE);
     if(!slots[d].valid)continue;
     conflict=true;
     if((mode&1)&&slots[d].latest>simulated)simulated=slots[d].latest;
   }
   if(conflict){
      ++aliases;
      mixed+=!inst->D.valid||inst->D.is_int;
      if(simulated>ready){++changed;saved+=simulated-ready;peaklag=std::max(peaklag,simulated-ready);}
   }
 }
 void submit(U* rf,unsigned d,bool vector,U at){
    if(!vector){assert(!slots[d].valid);rf[d]=at;return;}
    assert(32<=d&&d<64);
    auto&s=slots[d];
    if(s.valid){if(detailed){++repeat;shorter+=s.peak>at;}}
    else{
      s.valid=true;s.peak=0;assert(active<RFSIZE);touched[active++]=d;
    }
    s.latest=at;s.peak=std::max(s.peak,at);
    if(!(mode&1))rf[d]=(mode&2)?s.peak:s.latest;
 }
 void publish(U*rf){
    for(unsigned k=0;k<active;++k){
      unsigned d=touched[k];auto&s=slots[d];assert(s.valid);
      if(mode&1)rf[d]=(mode&2)?s.peak:s.latest;
      s.valid=false;
    }
    active=0;
 }
 void report(){
    assert(!active);
    std::cout<<"SIMD_HOLD "<<uops<<" "<<multi<<" "<<aliases<<" "<<mixed<<" "<<repeat<<" "<<shorter<<" "<<changed<<" "<<saved<<" "<<peaklag<<std::endl;
 }
};
inline State queue;
}
