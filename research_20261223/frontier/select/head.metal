#include <metal_stdlib>
using namespace metal;
struct Meta { int D,V,B,N,C,S,T,R; float coef; };
struct Best { float a; int i; float b; int pad; };
kernel void probe(device const float4 *x [[buffer(0)]],device const float4 *w [[buffer(1)]],
                  device const int *ids [[buffer(2)]],device float *values [[buffer(3)]],
                  device float *bound [[buffer(4)]],constant Meta &m [[buffer(5)]],
                  uint t [[thread_position_in_grid]],uint lane [[thread_index_in_simdgroup]]){
    int pair=t>>5,z=pair/m.C,k=pair%m.C;
    if(z>=m.B*m.N)return;
    int j=ids[(z/m.N)*m.C+k],q=m.D/4;
    float a=0,n=0;
    for(int i=lane;i<q;i+=32){
        float4 y=x[z*q+i];
        a+=dot(y,w[j*q+i]);
        if(!k)n+=dot(y,y);
    }
    a=simd_sum(a);n=simd_sum(n);
    if(!lane){
       values[pair]=a;
       if(!k)bound[z]=m.coef*sqrt(n)+1e-5f;
    }
}
kernel void route(device const float *values [[buffer(0)]],device const float *bound [[buffer(1)]],
                  device const int *parents [[buffer(2)]],device int *sel [[buffer(3)]],
                  device int *overflow [[buffer(4)]],constant Meta &m [[buffer(5)]],
                  uint t [[thread_position_in_grid]]){
    if(int(t)>=m.B)return;
    ulong live=1;int used=0,offset=t*m.N;
    for(int j=0;j<m.N;j++)if(live&(1ul<<j)){
       int z=offset+j;
       if(used<m.S)sel[t*m.S+used]=z;
       used++;
       float best=-INFINITY;
       for(int k=0;k<m.C;k++)best=max(best,values[z*m.C+k]);
       for(int k=j+1;k<m.N;k++){
          if(parents[offset+k]==j&&values[z*m.C+(k-1)]>=best-2*bound[z])live|=1ul<<k;
       }
    }
    overflow[t]=used;
    for(int j=used;j<m.S;j++)sel[t*m.S+j]=-1;
}
kernel void gather(device const float4*x [[buffer(0)]],device const int *sel [[buffer(1)]],
                   device float4*dst [[buffer(2)]],constant Meta &m [[buffer(3)]],
                   uint t [[thread_position_in_grid]]){
   if(int(t)>=m.R*(m.D/4))return;
   int q=m.D/4;
   dst[t]=x[max(0,sel[t/q])*q+(t%q)];
}
template<bool guard>
inline Best localMax(Best v){
    float a=simd_max(v.a);
    int i=simd_min(v.a==a?v.i:INT_MAX);
    float b=guard?simd_max(v.i==i?v.b:v.a):-INFINITY;
    return Best{a,i,b,0};
}
template<bool guard>
inline Best totalMax(Best v,threadgroup Best* buf,uint t,uint rank,uint lane){
    v=localMax<guard>(v);
    if(!lane)buf[rank]=v;
    threadgroup_barrier(mem_flags::mem_threadgroup);
    Best q=lane<4?buf[lane]:Best{-INFINITY,INT_MAX,-INFINITY,0};
    return localMax<guard>(q);
}
template<bool guard>
inline void partialImpl(device const float *y,device Best *tiles,constant Meta &m,threadgroup Best *buf,
                        uint block,uint t,uint rank,uint lane){
    int row=block/m.T,base=(block%m.T)*2048;
    Best v={-INFINITY,INT_MAX,-INFINITY,0};
    for(int j=base+t;j<min(base+2048,m.V);j+=128){
       float x=y[row*m.V+j];
       if(x>v.a){if(guard)v.b=v.a;v.a=x;v.i=j;}
       else if(guard)v.b=max(v.b,x);
    }
    v=totalMax<guard>(v,buf,t,rank,lane);
    if(!t)tiles[block]=v;
}
template<bool guard>
inline void finalImpl(device const Best *tiles,device Best *out,constant Meta &m,threadgroup Best *buf,
                      uint block,uint t,uint rank,uint lane){
    Best v=int(t)<m.T?tiles[block*m.T+t]:Best{-INFINITY,INT_MAX,-INFINITY,0};
    v=totalMax<guard>(v,buf,t,rank,lane);
    if(!t)out[block]=v;
}
#define DEF(name,call,type,check) \
kernel void name(device const type *y [[buffer(0)]],device Best *out [[buffer(1)]],constant Meta &m [[buffer(2)]], \
      uint block [[threadgroup_position_in_grid]],uint t [[thread_index_in_threadgroup]], \
      uint rank [[simdgroup_index_in_threadgroup]],uint lane [[thread_index_in_simdgroup]]){ \
  threadgroup Best buf[4]; call<check>(y,out,m,buf,block,t,rank,lane); }
DEF(partialDense,partialImpl,float,false)
DEF(partialGuard,partialImpl,float,true)
DEF(finalDense,finalImpl,Best,false)
DEF(finalGuard,finalImpl,Best,true)
