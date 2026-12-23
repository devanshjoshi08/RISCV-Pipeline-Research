// Shared C++/Metal seven-limb arithmetic. All values are nonnegative
// and bounded by 2^192 inclusive. The largest multiplication is 96x96
// bits plus possible unit endpoint bits.
struct Wide { uint d[7]; };
inline Wide small(uint a){
    Wide x={{a,0,0,0,0,0,0}};return x;
}
inline bool lesswide(Wide a,Wide b){
    for(int i=6;i>=0;--i)if(a.d[i]!=b.d[i])return a.d[i]<b.d[i];
    return false;
}
inline Wide minwide(Wide a,Wide b){return lesswide(a,b)?a:b;}
inline Wide pluswide(Wide a,Wide b){
    ulong c=0;
    for(int i=0;i<7;i++){c=ulong(a.d[i])+b.d[i]+(c>>32);a.d[i]=uint(c);}
    return a;
}
inline Wide minuswide(Wide a,Wide b){
    ulong c=0;
    for(int i=0;i<7;i++){c=ulong(a.d[i])-b.d[i]-(c>>63);a.d[i]=uint(c);}
    return a;
}
inline int bitlen(Wide a){
    for(int i=6;i>=0;--i)if(a.d[i])return 32*(i+1)-int(CLZ(a.d[i]));
    return 0;
}
inline Wide mulwide(Wide a,Wide b){
    Wide v=small(0);
    int u=(bitlen(a)+31)/32,w=(bitlen(b)+31)/32;
    for(int i=0;i<u;i++){
        ulong c=0;
        for(int j=0;j<w&&i+j<7;j++){
            c=ulong(a.d[i])*ulong(b.d[j])+v.d[i+j]+(c>>32);
            v.d[i+j]=uint(c);
        }
        if(i+w<7)v.d[i+w]=uint(c>>32);
    }
    return v;
}
inline Wide shiftwide(Wide b,int bits){
    Wide v=small(0);int w=bits/32,k=bits%32;
    for(int i=w;i<7;i++){
        v.d[i]=b.d[i-w]<<k;
        if(k&&i>w)v.d[i]|=b.d[i-w-1]>>(32-k);
    }
    return v;
}
inline void splitwide(Wide a,Wide b,TH Wide& quotient,TH Wide& remainder){
    int n=bitlen(a),m=bitlen(b);
    if(n<m){quotient=small(0);remainder=a;return;}
    if(n<=64){
        ulong x=(ulong(a.d[1])<<32)|a.d[0],y=(ulong(b.d[1])<<32)|b.d[0];
        ulong q=x/y,r=x-q*y;
        quotient=small(uint(q));quotient.d[1]=uint(q>>32);
        remainder=small(uint(r));remainder.d[1]=uint(r>>32);return;
    }
    Wide q=small(0);
    for(int k=n-m;k>=0;--k){
        Wide d=shiftwide(b,k);
        if(!lesswide(a,d)){
            a=minuswide(a,d);
            q.d[k/32]|=uint(1)<<(k%32);
        }
    }
    quotient=q;remainder=a;
}
struct RankNode {Wide q,p,r;uint phase;};
// For a nontrivial source or for a splice the ordinal always lies
// beyond the initial common/common rectangle.
inline void unpack_source(TH RankNode *v,int i){
    int l=i*2,r=l+1;
    Wide a=minwide(v[l].p,v[l].q),b=minwide(v[r].p,v[r].q);
    Wide u=minuswide(v[l].q,a),w=minuswide(v[r].q,b);
    Wide t=minuswide(v[i].r,mulwide(a,b)),c=mulwide(u,b);
    if(lesswide(t,c)){
        splitwide(t,b,v[l].r,v[r].r);
        v[l].r=pluswide(v[l].r,a);
    }else{
        splitwide(minuswide(t,c),w,v[l].r,v[r].r);
        // 01 and 11 are contiguous and share the same right radix.
        v[r].r=pluswide(v[r].r,b);
    }
}
inline Wide pack_target(TH RankNode *v,int i){
    int l=i*2,r=l+1;
    Wide a=minwide(v[l].p,v[l].q),b=minwide(v[r].p,v[r].q);
    Wide x=v[l].r,y=v[r].r;
    // 00 and 10 are contiguous, as are 01 and 11.
    if(lesswide(y,b))return pluswide(mulwide(x,b),y);
    return pluswide(pluswide(mulwide(v[l].p,b),mulwide(x,minuswide(v[r].p,b))),minuswide(y,b));
}
inline int leaf_transfer(DEV const int *p,DEV const int *q,
    TG const uint *prefix,uint before,uint salt,int x,TH uint& rank){
    uint old=weight(p,uint(x));
    if(rank<old)return x;
    uint at=(before+rank-old+salt)%prefix[31];
    uint k=0;
    for(uint stride=16;stride;stride>>=1)if(prefix[k+stride-1]<=at)k+=stride;
    uint start=k?prefix[k-1]:0;
    for(uint i=k*64;i<k*64+64;i++){
        uint a=weight(p,i),b=weight(q,i);
        if(a<=b)continue;
        if(at-start<a-b){rank=b+(at-start);return int(i);}
        start+=a-b;
    }
    return -1;
}
inline uint rank_transport(DEV const int *p,DEV const int *q,TG const uint *prefix,
    TG const uint *before,DEV const uint *salt,TH int *ids,TH const uint *rank,TH Wide& returned){
    RankNode v[16];
    for(int i=8;i<16;i++){
        int h=i-8;
        v[i].q=small(weight(q+2048*h,uint(ids[h])));
        v[i].p=small(weight(p+2048*h,uint(ids[h])));
        v[i].r=small(rank[h]);v[i].phase=0;
    }
    for(int i=7;i>0;--i){
        v[i].q=mulwide(v[2*i].q,v[2*i+1].q);
        v[i].p=mulwide(v[2*i].p,v[2*i+1].p);
        v[i].r=pluswide(mulwide(v[2*i].r,v[2*i+1].q),v[2*i+1].r);
        v[i].phase=0;
    }
    int i=1;uint ticks=0;
    // At most seven nontrivial internal nodes and one splice per node.
    // Each split causes two descents and two returns, hence 1+4*14.
    for(;i&&ticks<57;ticks++){
        if(!v[i].phase){
            if(lesswide(v[i].r,v[i].p)){i/=2;continue;}
            if(i>=8){
                int h=i-8;
                uint a=v[i].r.d[0];
                ids[h]=leaf_transfer(p+h*2048,q+h*2048,prefix+h*32,before[h],salt[h]>>8,ids[h],a);
                if(ids[h]<0)return 0;
                v[i].q=small(weight(q+h*2048,uint(ids[h])));
                v[i].p=small(weight(p+h*2048,uint(ids[h])));
                v[i].r=small(a);
                i/=2;continue;
            }
            unpack_source(v,i);v[i].phase=1;i*=2;continue;
        }
        if(v[i].phase&1){v[i].phase++;i=i*2+1;continue;}
        v[i].q=mulwide(v[2*i].q,v[2*i+1].q);
        v[i].p=mulwide(v[2*i].p,v[2*i+1].p);
        v[i].r=pack_target(v,i);
        if(lesswide(v[i].r,v[i].q)){
            if(v[i].phase!=2)return 0;
            unpack_source(v,i);v[i].phase=3;i*=2;
        }else{v[i].phase=0;i/=2;}
    }
    returned=v[1].r;
    return i?0:ticks;
}
