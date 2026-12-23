// CPU adapter around the unchanged arithmetic include. All input frequencies
// and positions are supplied by the test. Build prefixes once per law pair.
#include <bit>
#include <array>
#include <cassert>
#include <cstdint>
using uint=uint32_t;
using ulong=uint64_t;
#define TH
#define TG
#define DEV
#define CLZ(x) std::countl_zero(x)
inline uint weight(const int*c,uint j){return c[j]-(j?c[j-1]:0);}
#include "../../frontier/music/rank.inc"
namespace {
struct Tables {
  std::array<int,8*2048> q{},p{};
  std::array<uint,8*32> positive{};
  std::array<uint,8*2048> prior{};
};
Tables t[2];
}
extern "C" void setup(int side,int n,const uint* positions,const uint* source,const uint* target){
  Tables &z=t[side];
  for(int i=0;i<8;i++){
    uint low=0,high=0,qs=0,ps=0;
    int j=0;
    for(int k=0;k<2048;k++){
      z.prior[2048*i+k]=low;
      if(j<n && positions[i*n+j]==uint(k)){
        uint a=source[i*n+j],b=target[i*n+j];++j;
        qs+=a; ps+=b;
        if(a>b)low+=a-b;else high+=b-a;
      }
      z.q[2048*i+k]=qs; z.p[2048*i+k]=ps;
      if((k+1)%64==0)z.positive[32*i+k/64]=high;
    }
    assert(j==n && qs==ps && low==high);
  }
}
extern "C" int go(int side,int* ids,const uint* rank,const uint* salt,uint* out){
  Tables& z=t[side];
  uint b[8];
  for(int i=0;i<8;i++){
    assert(ids[i]>=0 && ids[i]<2048 && rank[i]<weight(z.q.data()+i*2048,ids[i]));
    b[i]=z.prior[2048*i+ids[i]];
  }
  Wide r;
  int ticks=rank_transport(z.p.data(),z.q.data(),z.positive.data(),b,salt,ids,rank,r);
  for(int k=0;k<7;k++)out[k]=r.d[k];
  return ticks;
}
