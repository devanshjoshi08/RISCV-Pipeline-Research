#pragma once
// 7 nested membership tests. The first miss stops the threshold. 14336 bits
// plus a 10-bit expiration counter at 1024 conditional updates per sweep.
// Count bits, not array bytes. The simulation expands each membership cell.
struct Nested {
 static constexpr int A=7;
 u8 bits[2][A][1024]{};
 void step(u64 pc,bool y,const unsigned*idx,const unsigned*tag){
    int t=ordinal-1;
    bool dual=mode==DUAL;
    bool blind=mode==ROWANY;
    int lifetime=mode==ROWLONG?4096:mode==ROWSHORT?256:1024;
    int period=lifetime/64;
    // One row of all levels expires together every period updates. Under
    // DUAL, clear a half-bank at the boundary and retain the previous epoch.
    int half=(t>>9)&1;
    if(dual){
       if(!(t&511))for(auto &family:bits)for(auto&b:family)fill(b+512*half,b+512*half+512,0);
    }else if(!(t&(period-1))){
       int row=(t/period)&63;
       for(auto &family:bits)for(auto&b:family)fill(b+16*row,b+16*row+16,0);
    }
    u64 p=hash_pc(pc),q=(idx[1]<<16)|tag[1];
    u32 key=p^(q>>2)^(q<<5)^(q>>13);
    if(mode==ROWPC)key=p;
    int best=0;bool good=true;
    for(int a=0;a<A;a++){
       int i=1+4*a;
       u32 x=rotl<u32>(p,a*3+2)^rotl<u32>(idx[i],a*7+3)^rotl<u32>(tag[i],a*5);
       int h=fold(x,10);
       bool ok;
       if(dual){
          int lo=h&511;
          ok=bits[!y][a][lo]||bits[!y][a][lo+512];bits[y][a][lo+half*512]=1;
       }else{
          int b=mode==ROWIND?h:((key&63)<<4)|(h&15);
          bool dest=blind?((h>>4)&1):y,probe=blind?dest:mode==ROWSAME?y:!y;
          ok=bits[probe][a][b];bits[dest][a][b]=1;
       }
       good&=ok;
       if(good)best=i;
    }
    if(best&&mode==ROWMID)best=min(best+2,N-1);
    deny=((1u<<(best+1))-1)&~1u;
 }
};
inline Nested nested{};
