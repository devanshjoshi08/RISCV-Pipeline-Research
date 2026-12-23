// One SIMD group per active row. Select a tile, then a token in that tile.
// At each choice use a fresh 24-bit ticket and integers throughout the scan.
uint gid=thread_position_in_grid.x;
uint lane=gid%32, row=gid/32;
float tm[4], den[4], tok[4];
float m=-1e25f;
for(uint i=0;i<4;i++){
    uint tile=i*32+lane,t=(row*99+tile)*3;
    tm[i]=tile<99?meta[t]:-1e25f;
    den[i]=tile<99?meta[t+1]:0.f;
    tok[i]=tile<99?meta[t+2]:0.f;
    m=max(m,tm[i]);
}
m=metal::simd_max(m);
float D=0.f,S=0.f;
for(uint i=0;i<4;i++){
   D+=den[i]*metal::exp(tm[i]-m);
   tok[i]*=metal::exp((tm[i]-m)*1.25f);S+=tok[i];
}
D=metal::simd_sum(D);
S=metal::simd_sum(S);
uint counts[4], total=0;
for(uint i=0;i<4;i++){
   counts[i]=uint(tok[i]*(1073741824.f/S)+.5f);
   total+=counts[i];
}
uint scan=metal::simd_prefix_exclusive_sum(total);
uint rank=uint((ulong(u[row*2])*ulong(metal::simd_sum(total)))>>24);
uint tile=0;
for(uint i=0;i<4;i++){
   if(rank>=scan&&rank<scan+counts[i])tile=i*32+lane;
   scan+=counts[i];
}
tile=metal::simd_sum(tile);
uint t=(row*99+tile)*3;
float off=meta[t], scale=1073741824.f/meta[t+2];
uint bins[16],sum=0;
for(uint i=0;i<16;i++){
    uint c=tile*512+i*32+lane;
    float r=c<50257?metal::exp((float(z[row*50258+c])-off)*1.25f):0.f;
    bins[i]=uint(r*scale+.5f);
    sum+=bins[i];
}
scan=metal::simd_prefix_exclusive_sum(sum);
rank=uint((ulong(u[row*2+1])*ulong(metal::simd_sum(sum)))>>24);
uint v=0;
for(uint i=0;i<16;i++){
   if(rank>=scan&&rank<scan+bins[i])v=tile*512+i*32+lane;
   scan+=bins[i];
}
v=metal::simd_sum(v);
if(lane==0){
    float p=metal::exp(float(z[row*50258+v])-m)/D;
    mark[row*2]=int(v);
    mark[row*2+1]=int(metal::clamp(p*16777216.f+.5f,1.f,16777216.f));
}
