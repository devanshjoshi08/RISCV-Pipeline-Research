// One threadgroup. Carry the shifted CDF by an offset, without copying it.
// Columns after the first rejection have no effect on verification.
// They can be updated from conditional logits on the discarded prefix.
uint idx=thread_position_in_grid.x;
uint col=idx/256,h=(idx/32)%8,lane=idx%32;
threadgroup int count,stored,last,limit;
if(idx==0){
    int n=metal::min(4,int(state[3]-state[0]));
    int first=n,edits=0;
    for(int j=0;j<n;j++){
        int d=0;
        for(int b=0;b<8;b++)d+=int(chosen[j*8+b]!=state[16+j*8+b]);
        if(d){first=j;edits=d;break;}
    }
    int add=metal::min(n,first+1);
    count=add;last=n-1;stored=n-add;
    limit=metal::min(4,int(state[3]-state[0]-add));
    next[0]=state[0]+add;
    next[1]=metal::min(3,add);
    next[2]=state[2]+1;
    next[3]=state[3];
    next[4]=state[4]+int(first<n);
    next[5]=state[5]+edits;
    next[6]=state[6]+stored;
    next[7]=state[7]+n;
    next[8]=add;
    next[9]=first;
    for(int i=10;i<16;i++)next[i]=0;
    for(int i=0;i<8;i++)inputs[i]=chosen[(add-1)*8+i];
}
threadgroup_barrier(mem_flags::mem_threadgroup);
uint old=metal::min(uint(last),col+uint(count));
device const int *p=target+(old*8+h)*2048;
device const uint *u=tape+(uint(state[2])*4+col)*stride;
int pick=0;
if(col<uint(limit)){
    if(col<uint(stored) && style<2)pick=refresh[old*8+h];
    else if(style==3){
        uint where=uint(state[0]+count)+col;
        auto g=noise+(where*8+h)*2048;
        float best=-1.0f;uint token=0;
        for(uint j=lane;j<2048;j+=32){
            float z=float(weight(p,j))*g[j];
            if(z>best){best=z;token=j;}
        }
        float peak=metal::simd_max(best);
        pick=int(metal::simd_min(best==peak?token:2048u));
    }else pick=draw(p,u[40+h]>>8);
}
if(!lane){
    next[16+col*8+h]=pick;
    if(col<3)inputs[(col+1)*8+h]=col<uint(limit)?pick:2048;
}
