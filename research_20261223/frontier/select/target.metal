
constant constexpr int EMB=INNER, KV=EMB==576?192:128, FF=EMB==576?1536:4864, QKV=EMB+2*KV;
struct Layer { int n,base,add,bias; };
kernel void embeddings(device const bfloat *w [[buffer(0)]],device const int* nodes [[buffer(1)]],
   device float* x [[buffer(2)]],constant Layer& l [[buffer(3)]],uint t [[thread_position_in_grid]]){
   int i=t/EMB;if(i>=l.n)return;
   x[t]=float(w[nodes[i*34]*EMB+t%EMB]);
}
// One SIMD group per row. The reduction and BF16 conversion are independent of batch size.
kernel void rmsnow(device float* x [[buffer(0)]],device const bfloat* scale [[buffer(1)]],
   device bfloat* y [[buffer(2)]],device const float* add [[buffer(3)]],
   constant Layer& l [[buffer(4)]],uint t [[thread_position_in_grid]],uint lane [[thread_index_in_simdgroup]]){
   int i=t/32;if(i>=l.n)return;
   float sum=0;
   for(int j=lane;j<EMB;j+=32){
      int z=i*EMB+j;
      float a=x[z];
      if(l.add){a+=add[z];x[z]=a;}
      sum+=a*a;
   }
   float r=rsqrt(simd_sum(sum)/float(EMB)+(EMB==576?1e-5f:1e-6f));
   for(int j=lane;j<EMB;j+=32){
      int z=i*EMB+j;
      y[z]=bfloat(x[z]*r*float(scale[j]));
   }
}
kernel void rotary(device float* qkv [[buffer(0)]],device const bfloat* bias [[buffer(1)]],
   device const float2* phase [[buffer(2)]],device const int* nodes [[buffer(3)]],
   device float* kv [[buffer(4)]],constant Layer &l [[buffer(5)]],uint t [[thread_position_in_grid]]){
   constexpr int F=(EMB+KV)/2;
   int i=t/(F+KV),j=t%(F+KV);if(i>=l.n)return;
   int kvo=(i+l.base)*2*KV;
   if(j>=F){
       int k=j-F;int a=EMB+KV+k;
       kv[kvo+KV+k]=qkv[i*QKV+a]+(l.bias?float(bias[a]):0.f);return;
   }
   int lane=j%32,h=j/32,k=h*64+lane;
   float a=qkv[i*QKV+k]+(l.bias?float(bias[k]):0.f);
   float b=qkv[i*QKV+k+32]+(l.bias?float(bias[k+32]):0.f);
   float2 cs=phase[(nodes[i*34+1]-1)*32+lane];
   float u=a*cs.x-b*cs.y,v=b*cs.x+a*cs.y;
   if(k<EMB){qkv[i*QKV+k]=u;qkv[i*QKV+k+32]=v;}
   else{kv[kvo+k-EMB]=u;kv[kvo+k-EMB+32]=v;}
}
kernel void attend(device const float* qkv [[buffer(0)]],device const float* kv [[buffer(1)]],
   device const int* nodes [[buffer(2)]],device bfloat* dst [[buffer(3)]],
   constant Layer& l [[buffer(4)]],uint t [[thread_position_in_grid]],uint lane [[thread_index_in_simdgroup]]){
   int i=t/(EMB/2);if(i>=l.n)return;
   int h=(t/32)%(EMB/64),a=h*64+lane,b=h/(EMB/KV)*64+lane;
   int p=i*QKV+a;
   float2 q=float2(qkv[p],qkv[p+32]);
   int n=nodes[i*34+1];
   float2 agg=0;float scale=0,mx=-INFINITY;
   for(int j=0;j<n;j++){
      int z=nodes[i*34+2+j]*2*KV+b;
      float v=simd_sum(dot(q,float2(kv[z],kv[z+32])))*.125f;
      float u=max(mx,v),r=exp(mx-u),w=exp(v-u);
      mx=u;scale=scale*r+w;
      agg=agg*r+w*float2(kv[z+KV],kv[z+KV+32]);
   }
   int k=i*EMB+a;
   dst[k]=bfloat(agg.x/scale);dst[k+32]=bfloat(agg.y/scale);
}
kernel void gated(device const float* gateup [[buffer(0)]],device bfloat* res [[buffer(1)]],
   constant Layer& l [[buffer(2)]],uint t [[thread_position_in_grid]]){
   if(int(t)>=l.n*FF)return;
   int a=t+(t/FF)*FF;
   float u=gateup[a];
   res[t]=bfloat((u/(1.f+exp(-u)))*gateup[a+FF]);
}
