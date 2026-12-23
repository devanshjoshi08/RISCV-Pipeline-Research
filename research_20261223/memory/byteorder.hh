#pragma once
#include "propagate.hh"
namespace roles {
struct Length {
  int n=0;bool conflict=false;
  void observe(U d){
     if(!d||d>15||(n&&n!=int(d)))conflict=true;
     else n=int(d);
  }
  int bound()const{return conflict?15:n?n:15;}
};
struct ByteOrders {
   Proof& p;
   std::vector<Trial> normal,reverse;
   std::unordered_map<U,Length> lengths;
   ByteOrders(Proof& p,const char* file,int n):p(p){
      v2::Stream f(file);U prior=0;
      for(int i=1;i<=n;i++){
         auto&r=f.next();if(prior)lengths[prior].observe(r.pc()-prior);
         prior=r.address(4)?r.pc():0;
      }
   }
   static int minimum(const Equation& q,const Roles& z){
      // MOVBE 0F 38 F1 /r. Ignore optional prefixes and most displacement costs.
      // +1 address-size-independent operand-size prefix for 16b, REX.W for 64b.
      int single=0,n=0;bool rex=z.width==8,sib=false;
      for(int j=0;j<z.count;j++)if(q.factor[j]||q.from==j){
         int order=0;
         for(int k=0;k<4;k++){
            int reg=(z.key>>(32+8*k))&255;
            if(!reg||reg==26)continue;
            if(order++==j){
               if(reg>=11)rex=true;
               if(q.factor[j]){single=reg;n++;if(q.factor[j]!=1)sib=true;}
               break;
            }
         }
      }
      if(n>=2||(n==1&&(single==6||single==15)))sib=true; // RSP, R12
      int disp=(n==0)?4:n==1&&(single==5||single==16)?1:0; // RBP, R13
      return 4+int(z.width==2)+int(rex)+int(sib)+disp;
   }
   void invert(){
      for(auto&e:p.events){
         int width=p.state.table[p.pc[e.pc]].width;
         assert(width==2||width==4||width==8);
         e.value=__builtin_bswap64(e.value)>>(64-width*8);
      }
   }
   void solve(int depth){
      p.solve(depth,true);normal=p.result;
      invert();p.solve(depth,true);reverse=p.result;invert();p.result=normal;
      for(auto& t:reverse)t.free.erase(std::remove_if(t.free.begin(),t.free.end(),[](auto&q){return q.from==3;}),t.free.end());
   }
   void select(int order){
      p.result=normal;
      if(!order)return;
      for(int j=0;j<int(p.result.size());j++)if(!reverse[j].free.empty()){
         auto&t=p.result[j].free;int bound=lengths[p.pc[j]].bound();
         auto& z=p.state.table[p.pc[j]];
         for(auto&q:reverse[j].free)if(order==1||minimum(q,z)<=bound)t.push_back(q);
      }
   }
};
}
