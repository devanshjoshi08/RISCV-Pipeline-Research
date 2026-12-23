// CDF-defined product law with leaf and full-tuple maximality.
// HNUM, VOCAB are compile-time constants. caller provides first leaf map.
inline Wide encode_tuple(TH const uint* src,TH const uint* dst,TH const uint* rank,TH Wide& mass){
    Wide z=small(0);
    mass=small(1);
    for(int i=0;i<HNUM;i++){
        uint c=src[i]<dst[i]?src[i]:dst[i];
        Wide b=small(c);
        if(rank[i]<c)z=pluswide(mulwide(z,b),small(rank[i]));
        else z=pluswide(mulwide(mass,b),pluswide(mulwide(z,small(src[i]-c)),small(rank[i]-c)));
        mass=mulwide(mass,small(src[i]));
    }
    return z;
}
inline Wide volume(TH const uint* counts){
    Wide mass=small(1);
    for(int i=0;i<HNUM;i++)mass=mulwide(mass,small(counts[i]));
    return mass;
}
inline bool decode_tuple(TH const uint* src,TH const uint* dst,TH uint* rank,Wide z){
    Wide cut[HNUM];
    Wide a=small(1);
    for(int i=0;i<HNUM;i++){
        uint c=src[i]<dst[i]?src[i]:dst[i];
        cut[i]=mulwide(a,small(c));
        a=mulwide(a,small(src[i]));
    }
    if(!lesswide(z,a))return false;
    for(int i=HNUM-1;i>=0;i--){
        uint c=src[i]<dst[i]?src[i]:dst[i];
        bool first=lesswide(z,cut[i]);
        Wide v=first?z:minuswide(z,cut[i]);
        Wide r;
        uint radix=first?c:src[i]-c;
        if(!radix)return false;
        splitwide(v,small(radix),z,r);
        rank[i]=r.d[0]+(first?0:c);
    }
    return bitlen(z)==0;
}
inline uint direct_transport(DEV const int *p,DEV const int *q,TG const uint *prefix,
    TG const uint *before,DEV const uint *salt,TH int *ids,TH const uint *rank,
    TG const int *sole, TG const uint *sRank){
    uint src[HNUM],dst[HNUM],r[HNUM];
    bool equal=true,sourceOnly=false,targetOnly=false;
    for(int i=0;i<HNUM;i++){
        equal &= (ids[i]==sole[i]);
        sourceOnly |= !weight(p+i*VOCAB,uint(ids[i]));
        targetOnly |= !weight(q+i*VOCAB,uint(sole[i]));
    }
    if(equal)return 1;
    if(sourceOnly&&targetOnly){
        for(int i=0;i<HNUM;i++)ids[i]=sole[i];
        return 2;
    }
    if(!sourceOnly){
        for(int i=0;i<HNUM;i++){
            src[i]=weight(q+i*VOCAB,uint(ids[i]));
            dst[i]=weight(p+i*VOCAB,uint(ids[i]));
        }
        Wide count;
        Wide initial=encode_tuple(src,dst,rank,count);
        if(lesswide(initial,volume(dst)))return 3;
    }
    for(int i=0;i<HNUM;i++){ids[i]=sole[i];r[i]=sRank[i];}
    if(targetOnly)return 4;
    for(uint d=0;d<HNUM;d++){
        for(int i=0;i<HNUM;i++){
            src[i]=weight(q+i*VOCAB,uint(ids[i]));
            dst[i]=weight(p+i*VOCAB,uint(ids[i]));
        }
        Wide den;
        Wide z=encode_tuple(dst,src,r,den);
        if(!lesswide(z,volume(src)))return d+4;
        if(!decode_tuple(src,dst,r,z))return 0;
        for(int i=0;i<HNUM;i++){
            if(r[i]<dst[i])continue;
            // A moved leaf can never move twice. before[] is still valid.
            ids[i]=leaf_transfer(p+i*VOCAB,q+i*VOCAB,prefix+i*32,before[i],salt[i]>>8,ids[i],r[i]);
            if(ids[i]<0)return 0;
        }
    }
    return 0;
}
