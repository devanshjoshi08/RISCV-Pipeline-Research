#pragma once
#include "../frontier/cut/model.hh"
using namespace cut;
struct Pressure {
   int lanes;
   long long prefix=0,offset=0;
   int slots[3][64]{},next[3]{};
   int free[64]{};
   int prev=0,maxwait=0,energyWins=0,packingWins=0;
   Pressure(int q):lanes(q){assert(lanes>0&&lanes<=64);}
   int bound(int release,int cost,int ret){
      assert(release>=prev);prev=release;
      // For every i..j, K*ret_j >= K*release_i + prefix_j - prefix_(i-1).
      offset=max(offset,(long long)lanes*release-prefix);prefix+=cost;
      int volume=(prefix+offset+lanes-1)/lanes,whole=0;
      // For each length threshold c, truncate all jobs >=c to length c.
      // Their earliest possible ordered prefix completion is the equal-job FIFO.
      constexpr int level[]{13,42,170};
      for(int k=0;k<3&&cost>=level[k];k++){
         int& s=slots[k][next[k]];
         s=max(s,release)+level[k];
         whole=max(whole,s);next[k]=(next[k]+1)%lanes;
      }
      energyWins+=volume>max(ret,whole);packingWins+=whole>max(ret,volume);
      return max(volume,whole);
   }
   int launch(int release,int cost,int mustHold){
      assert(release>=prev);prev=release;
      auto& chosen=*min_element(free,free+lanes);
      int start=max(chosen,release);
      maxwait=max(maxwait,start-release);
      chosen=max(start+cost,mustHold);
      return chosen;
   }
};
