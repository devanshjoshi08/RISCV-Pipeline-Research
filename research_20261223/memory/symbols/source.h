#pragma once
#include <unordered_map>
namespace source_order {
using U=uint64_t;
struct Val{U value=0,pc=0,n=0;};
struct Writer{
    U pc,n,ea,size,ready;
    Val source,other;
    bool old_diff;
};
struct Problem{U pc=0,n=0,ready=0,ea=0;bool old_diff=false;};
static std::unordered_map<U,Writer> prior;
static std::unordered_map<U,std::pair<U,U>> scalar_read;
static Val regval[66]{};
static Problem pending[66]{};
static U source_loads[2]{},value_match[2]{},early[2]{},early_old[2]{},cycles[2]{},rejected=0;
static U use[2]{},branch[2]{},useold[2]{},direct[2]{},maxage=0,count=0;
static void verify(db_t *i,U *rf,U issue,U done){
   const U n=window_audit::macros+1;
   const bool measured=n>400000;
   regval[65]={0,0,1};assert(!VP_ENABLE);
   for(auto operand:{&i->A,&i->B,&i->C})if(operand->valid&&operand->log_reg<32){
      auto& p=pending[operand->log_reg];
      if(p.n&&p.n<n&&p.ready>issue&&measured){
         int arm=p.pc&1;
         use[arm]++;useold[arm]+=p.old_diff;direct[arm]+=done<p.ready;
         branch[arm]+=is_cond_br(i->insn_class);
         if(count++<8)std::cerr<<"DIRECT "<<p.n<<" "<<n<<" "<<std::hex<<(p.pc&~U(1))<<" "<<i->pc<<" "<<p.ea<<std::dec<<" "<<issue<<" "<<done<<" "<<p.ready<<" "<<p.old_diff<<std::endl;
         p=Problem{};
      }
   }
   const U addr=i->mirror;
   if(i->is_store){
      auto it=scalar_read.find(addr>>2);
      bool oldok=it!=scalar_read.end()&&it->second.first==i->size;
      U old=oldok?it->second.second:0;
      for(U block=addr>>2;block<=(addr+i->size-1)>>2;block++){
        auto adjacent=scalar_read.find(block-1);if(adjacent!=scalar_read.end()&&adjacent->second.first==8)scalar_read.erase(adjacent);scalar_read.erase(block);prior.erase(block);
      }
      if(i->paired_gpr&&addr%4==0){
         auto source=i->C.valid?i->C.log_reg:i->B.log_reg;
         auto other=i->mate;assert(source<32||source==65);
         U mask=i->size==8?~U(0):0xffffffffU;
         auto v=regval[source],w=regval[other];
         if(v.n&&w.n&&((v.value^w.value)&mask)){
            Writer z{i->pc,n,addr,i->size,source==65?0:rf[source],v,w,bool(oldok&&((old^v.value)&mask))};
            for(U block=addr>>2;block<=(addr+i->size-1)>>2;block++)prior[block]=z;
         }
      }
   }
   if(i->D.valid&&i->D.log_reg!=65){
      auto dst=i->D.log_reg;pending[dst]=Problem{};
      regval[dst]={i->D.value,i->pc,n};
      if(i->is_load&&dst<31&&i->addr_scalar&&addr%4==0&&(i->size==4||i->size==8)){
         int arm=i->paired_gpr;
         if(!arm)scalar_read[addr>>2]={i->size,i->D.value};
         auto z=prior.find(addr>>2);
         if(!measured||z==prior.end()||z->second.size!=i->size||z->second.ea!=addr)return;
         const Writer &w=z->second;
         auto h=prior.find((addr+i->size-1)>>2);
         if(h==prior.end()||h->second.n!=w.n)return;
         U mask=i->size==8?~U(0):0xffffffffU;
         source_loads[arm]++;
         if((w.source.value^i->D.value)&mask){rejected++;return;}
         value_match[arm]++;
         if(w.ready>done){
            early[arm]++;early_old[arm]+=w.old_diff;cycles[arm]+=w.ready-done;
            maxage=std::max(maxage,w.ready-done);
            pending[dst]={i->pc|U(arm),n,w.ready,addr,w.old_diff};
            if(early[arm]<=5)std::cerr<<"EARLY "<<arm<<" "<<w.source.n<<" "<<w.n<<" "<<n<<" "<<std::hex<<w.source.pc<<" "<<w.pc<<" "<<i->pc<<" "<<addr<<" "<<w.source.value<<" "<<w.other.value<<std::dec<<" "<<done<<" "<<w.ready<<" "<<w.old_diff<<std::endl;
         }
      }
   }
}
static void print(){
  std::cout<<"SOURCES";
  for(int k=0;k<2;k++)for(U x:{source_loads[k],value_match[k],early[k],early_old[k],cycles[k],use[k],direct[k],branch[k],useold[k]})std::cout<<" "<<x;
  std::cout<<" "<<maxage<<" "<<rejected<<std::endl;
}
}
