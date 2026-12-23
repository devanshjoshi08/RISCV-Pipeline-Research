#include "branch_io.h"
#include "seznec_cbp2025.h"
#include "residue.hh"
static CBP2025 bpu;
using namespace archive;
int main(){
 // Randomized append/undo stress against the pinned history update code.
 // The raw ring and other predictor structures are outside the packed row.
 File f;
 std::vector<State> states(1,save(bpu.active_hist));
 std::array<unsigned,H+C> symbols{};
 int t=0,floor=0;long undos=0,checks=0,overwrite=0;
 for(int i=0;i<50000;i++){
   auto code=scramble(i+21457);
   auto get=[&](int age){return age>=t?0u:symbols[(t-age-1)%(H+C)];};
   auto pc=code&0xfffffcULL;auto target=(code>>29)&0xfffffcULL;bool y=code&1;
   unsigned token=reverse((pc>>2)^(pc>>4)^(pc>>6)^(target>>1)^y);
   f.record(t,states[t],get,token);symbols[t%(H+C)]=token;
   assert(f.read(t)==states[t]);checks++;
   bpu.history_update(i,0,pc,1,y,target);t++;
   if(t>=int(states.size()))states.push_back(save(bpu.active_hist));
   else{states[t]=save(bpu.active_hist);overwrite++;}
   // Retired positions never become live again after a rollback.
   floor=std::max(floor,t-C);
   if(t>2&&(code>>48)%101==0){
      int limit=t-floor;assert(limit>=1&&limit<=C);
      for(int age=1;age<=limit;age++){
         assert(f.read(t-age)==states[t-age]);checks++;
      }
      int back=1+scramble(i+771)%limit;
      if(i%7==0)back=limit;
      auto&h=bpu.active_hist;h.ptghist+=back*5;
      t-=back;auto s=f.read(t);
      for(int j=0;j<D;j++){
         h.ch_i[j+1].comp=s[j][0];
         for(int p=1;p<3;p++)h.ch_t[p-1][j+1].comp=s[j][p];
      }
      assert(save(h)==states[t]);undos++;
   }
 }
 printf("steps,rollbacks,overwritten,checks,folds\n50000,%ld,%ld,%ld,%ld\n",undos,overwrite,checks,checks*D*3);
}
