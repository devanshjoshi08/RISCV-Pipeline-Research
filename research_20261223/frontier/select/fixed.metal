
#include <metal_tensor>
#include <MetalPerformancePrimitives/MetalPerformancePrimitives.h>
using namespace mpp::tensor_ops;
// Identical static A and B shapes. Only addresses and output stride differ
// between the subset and final projection. No split-K or reduced precision.
template<int BM,int BN,int SG>
inline void fixedTile(device bfloat*x, device bfloat*w,device float*y,constant Meta&m,uint tg){
   int row=(tg%(m.R/BM))*BM, col=(tg/(m.R/BM))*BN;
   constexpr auto desc=matmul2d_descriptor(BM,BN,INNER,false,true,false);
   matmul2d<desc,execution_simdgroups<SG>> op;
   auto a=tensor(x+row*INNER,extents<int,INNER,BM>{});
   auto b=tensor(w+col*INNER,extents<int,INNER,BN>{});
   auto c=tensor(y+row*m.V+col,extents<int,BN,BM>{},array<int,2>{1,m.V});
   op.run(a,b,c);
}
#define MMA(name,mr,nr,sg) \
kernel void name(device bfloat*x [[buffer(0)]],device bfloat*w [[buffer(1)]],device float*y [[buffer(2)]], \
                 constant Meta&m [[buffer(3)]],uint tg [[threadgroup_position_in_grid]]){fixedTile<mr,nr,sg>(x,w,y,m,tg);}
MMA(tile16,16,32,1)
MMA(tile32,32,64,2)
MMA(tile64,64,64,4)
kernel void packRows(device const uint4*x [[buffer(0)]],device const int *ids [[buffer(1)]],
                     device uint4*z [[buffer(2)]],constant Meta&m [[buffer(3)]],
                     uint t [[thread_position_in_grid]]){
    int j=t/(INNER/8);if(j>=m.R)return;
    int i=ids[j];z[t]=x[max(i,0)*(INNER/8)+(t%(INNER/8))];
}
kernel void selectPath(device const float *scores [[buffer(0)]],device const int *ids [[buffer(1)]],
                       device const int *parents [[buffer(2)]],device int *sel [[buffer(3)]],
                       device int *depth [[buffer(4)]],constant Meta&m [[buffer(5)]],
                       uint t [[thread_position_in_grid]]){
    if(int(t)>=m.B)return;
    int z=t*m.N,len=0;
    while(z>=0&&len<m.S){
       sel[t*m.S+len++]=z;
       int id=INT_MAX;float best=-INFINITY;
       for(int k=0;k<m.C;k++){
          int pos=t*m.C+k,j=ids[pos];float a=scores[z*m.V+pos];
          if(a>best||(a==best&&j<id)){best=a;id=j;}
       }
       int p=z%m.N;z=-1;
       for(int k=p+1;k<m.N;k++)if(parents[t*m.N+k]==p&&ids[t*m.C+k-1]==id){z=t*m.N+k;break;}
    }
    depth[t]=len;
    for(int j=len;j<m.S;j++)sel[t*m.S+j]=-1;
}
