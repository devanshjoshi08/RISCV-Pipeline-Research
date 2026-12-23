uint idx=thread_position_in_grid.x;
uint row=idx/256,local=idx%256,h=local/32,lane=local%32;
if(row>=uint(state[3]-state[0])){
    if(!local)for(uint j=0;j<8;j++)status[row*8+j]=0;
    return;
}
uint oldrow=metal::min(3u,row+uint(state[1]));
device const int *p=target+row*8*2048;
device const int *q=previous+oldrow*8*2048;
device const int *ph=p+h*2048,*qh=q+h*2048;
device const uint *salt=tape+(uint(state[2])*4+row)*32;
uint x=uint(state[16+row*8+h]);
uint base=lane*64,before=0,positive=0;
for(uint j=base;j<base+64;j++){
    int d=int(weight(ph,j))-int(weight(qh,j));
    if(d<0&&j<x)before+=uint(-d);
    if(d>0)positive+=uint(d);
}
threadgroup uint prefix[256];
threadgroup uint prior[8];
prefix[h*32+lane]=metal::simd_prefix_inclusive_sum(positive);
before=metal::simd_sum(before);
if(!lane)prior[h]=before;
threadgroup_barrier(mem_flags::mem_threadgroup);
if(!lane){
    uint r=uint(state[48+row*8+h]);
    int y=leaf_transfer(ph,qh,prefix+h*32,before,salt[h]>>8,int(x),r);
    heads[row*8+h]=y;
    ranks[row*8+h]=int(r);
}
if(!local&&!joint){
    for(int k=0;k<8;k++){status[row*8+k]=uint(k==7);coupled[row*8+k]=0;}
}
if(!local&&joint){
    int ids[8];uint inrank[8];
    for(uint j=0;j<8;j++){
        ids[j]=state[16+row*8+j];
        inrank[j]=uint(state[48+row*8+j]);
    }
    Wide out;
    uint ticks=rank_transport(p,q,prefix,prior,salt,ids,inrank,out);
    for(uint j=0;j<8;j++)coupled[row*8+j]=ids[j];
    for(uint j=0;j<7;j++)status[row*8+j]=out.d[j];
    status[row*8+7]=ticks;
}
