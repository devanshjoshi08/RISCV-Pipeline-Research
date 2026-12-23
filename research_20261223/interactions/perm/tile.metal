// One SIMD group per 512-token tile. Last tile excludes MASK.
uint gid=thread_position_in_grid.x;
uint lane=gid%32, tile=gid/32, row=tile/99, lo=(tile%99)*512;
float a[16], m=-1e25f;
for (uint i=0;i<16;i++){
    uint col=lo+i*32+lane;
    a[i]=col<50257?float(z[row*50258+col]):-1e25f;
    m=max(m,a[i]);
}
m=metal::simd_max(m);
float den=0.f, tok=0.f;
for(uint i=0;i<16;i++){
    float x=a[i]-m;
    den+=metal::exp(x);
    tok+=metal::exp(x*1.25f);
}
den=metal::simd_sum(den);
tok=metal::simd_sum(tok);
if(lane==0){
   meta[tile*3]=m;
   meta[tile*3+1]=den;
   meta[tile*3+2]=tok;
}
