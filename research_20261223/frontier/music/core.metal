// One CDF row per codebook. Each probability is an integer count on [0,2^24).
inline uint weight(device const int *c, uint j) {
    return uint(c[j]-(j==0?0:c[j-1]));
}
inline int draw(device const int *c,uint ticket) {
    int x=0;
    for(int step=1024;step>0;step>>=1)
        if(uint(c[x+step-1])<=ticket)x+=step;
    return x;
}
inline float coin(uint v){return (float(v>>9)+0.5f)*0x1p-23f;}
inline uint ticket(uint a,uint b,uint limit) {
    // floor(limit * ([a:b] / 2^64)), avoiding a lossy FP reduction.
    uint lo=a*limit;
    uint hi=metal::mulhi(a,limit);
    return hi+uint(lo+metal::mulhi(b,limit)<lo);
}
inline int residual(device const int *p,device const int *q,
                    uint a,uint b,uint lane){
    // A lane owns a contiguous run of 64 categories. Their sum fits in 24 bits.
    uint base=lane*64;
    uint m=0;
    for(uint j=base;j<base+64;j++)
        m+=uint(metal::max(0,int(weight(p,j))-int(weight(q,j))));
    uint total=metal::simd_sum(m);
    uint start=metal::simd_prefix_exclusive_sum(m);
    uint z=ticket(a,b,total),pick=0;
    if(z>=start && z<start+m){
        for(uint j=base;j<base+64;j++){
            start+=uint(metal::max(0,int(weight(p,j))-int(weight(q,j))));
            if(z<start){pick=j;break;}
        }
    }
    return int(metal::simd_max(pick));
}
// A balanced static dyadic hierarchy. Compute net mass of a sibling
// interval from both original CDFs in its own static token order.
inline int interval(device const int *p,device const int *q,
                    device const ushort *order,int start,int length,int lane){
    int t=0;
    for(int i=lane;i<length;i+=32){
        int j=order[start+i];
        t+=int(weight(p,j))-int(weight(q,j));
    }
    return metal::simd_sum(t);
}
inline int hierarchy(device const int *p,device const int *q,
                     device const ushort *order,uint x,
                     device const uint *rng,uint lane){
    int base=order[2048+x],amount=int(weight(p,x))-int(weight(q,x));
    int step=0;
    for(int len=1;len<2048;len*=2){
        int pair=base^len;
        int w=interval(p,q,order,pair,len,lane);
        float z=coin(rng[step++]);
        if(len==1024||(w>0&&z*float(-amount)<float(w))){
            base=pair;amount=w;
            for(int sub=len/2;sub>0;sub/=2){
                int left=interval(p,q,order,base,sub,lane);
                int right=amount-left;
                float v=coin(rng[step++]);
                if(v*float(metal::max(0,left)+metal::max(0,right))<float(metal::max(0,left))){
                    amount=left;
                }else{base+=sub;amount=right;}
            }
            return order[base];
        }
        amount+=w;base&=~len;
    }
    return -1;
}
