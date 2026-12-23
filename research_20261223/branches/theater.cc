#include "branch_io.h"
#include "seznec_cbp2025.h"
#include "residue.hh"
#include "theater.hh"
static CBP2025 bp;
using namespace archive;
using namespace unpack;
int main(){
 assert(feasible());
 Store s;long checks=0;int flips=0;
 std::array<State,C> ref{};
 std::array<unsigned,C> token{};
 auto train=[&](){
   assert(s.train==ref[s.c%C]);checks++;
   s.commit(token[s.c%C]);
 };
 auto recover=[&](int back){
   int t=s.tail-back;
   assert(t>=s.c);
   auto&h=bp.active_hist;h.ptghist+=5*back;
   s.redirect(t);assert(s.live==ref[t%C]);checks++;
   for(int j=0;j<D;j++){
      h.ch_i[j+1].comp=ref[t%C][j][0];
      h.ch_t[0][j+1].comp=ref[t%C][j][1];
      h.ch_t[1][j+1].comp=ref[t%C][j][2];
   }
 };
 int previous=-1;
 for(int i=0;i<100000;i++){
    u64 z=scramble(i+4099);
    if(s.tail-s.floor==C){
       if(i%59==0)recover(C);else train();
    }
    if((z&15)==3)for(int k=0;k<3&&s.c<s.tail;k++)train();
    auto pc=z&0xfffffcULL,target=(z>>27)&0xfffffcULL;bool y=z&1;
    int t=s.tail;
    auto f=save(bp.active_hist);
    token[t%C]=reverse((pc>>2)^(pc>>4)^(pc>>6)^(target>>1)^y);
    ref[t%C]=f;assert(f==s.live);checks++;
    s.push(token[t%C]);bp.history_update(i,0,pc,1,y,target);
    assert(s.live==save(bp.active_hist));checks++;
    if((z>>32)%181==0||i%113==30){
       for(int old=s.c;old<s.tail;old++){assert(s.check(old)==ref[old%C]);checks++;}
       int back=1+scramble(i+66)%(s.tail-s.c);
       if(i%3==0)back=s.tail-s.c;
       recover(back);
       if((i&1)&&s.tail>s.c)recover(1);
    }
    if(s.tail<=previous)flips++;previous=s.tail;
 }
 while(s.c<s.tail)train();
 assert(s.train==s.live);
 printf("steps,retired,samegroup,oldergroup,at_capacity,full_events,rolled_back,checks,folds\n");
 printf("100000,%d,%d,%d,%d,%d,%d,%ld,%ld\n",s.c,s.same,s.newer,s.oldest,s.full,s.overwrites,checks,checks*D*3);
}
