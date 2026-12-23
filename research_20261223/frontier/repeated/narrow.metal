#include <metal_stdlib>
#include <metal_tensor>
#include <MetalPerformancePrimitives/MetalPerformancePrimitives.h>
using namespace metal;
using namespace mpp::tensor_ops;
struct Shape {int R,N,K;};
template<int T,bool small>
inline void calc(device int8_t* x,device uchar* q,device int* y,constant Shape &m,uint tg){
  int row=(tg%(m.R/T))*T,col=(tg/(m.R/T))*T;
  constexpr auto desc=matmul2d_descriptor(T,T,int(dynamic_extent),false,true,false);
  matmul2d<desc,execution_simdgroups<T/16>> op;
  auto a=tensor(x+row*m.K,dextents<int,2>{m.K,T});
  auto c=tensor(y+row*m.N+col,extents<int,T,T>{},array<int,2>{1,m.N});
  if constexpr(small){
     auto b=tensor<device int4b_format,dextents<int,2>,tensor_inline>(q+col*m.K/2,dextents<int,2>{m.K,T});
     op.run(a,b,c);
  }else{
     auto b=tensor((device int8_t*)q+col*m.K,dextents<int,2>{m.K,T});
     op.run(a,b,c);
  }
}
#define FRAME(name,t,mix) \
kernel void name(device int8_t*x [[buffer(0)]],device uchar*q [[buffer(1)]],device int*y [[buffer(2)]], \
   constant Shape &m [[buffer(3)]],uint tg [[threadgroup_position_in_grid]]){calc<t,mix>(x,q,y,m,tg);}
FRAME(both32,32,false)
FRAME(half32,32,true)
FRAME(both64,64,false)
FRAME(half64,64,true)
