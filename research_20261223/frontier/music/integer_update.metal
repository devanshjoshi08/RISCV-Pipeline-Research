uint idx=thread_position_in_grid.x;
uint col=idx/8,h=idx%8;
threadgroup int count,limit,stored,last;
if(idx==0){
    int n=metal::min(4,int(state[3]-state[0]));
    int first=n,edits=0;
    int valid=state[11],maximum=state[12];
    for(int j=0;j<n;j++){
        valid+=int(!status[8*j+7]);
        maximum=metal::max(maximum,int(status[8*j+7]));
        if(first<n)continue;
        int d=0;
        for(int b=0;b<8;b++)d+=int(chosen[j*8+b]!=state[16+j*8+b]);
        if(d){first=j;edits=d;}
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
    next[10]=state[10];next[11]=valid;next[12]=maximum;
    for(int j=13;j<16;j++)next[j]=0;
    for(int j=0;j<8;j++)inputs[j]=chosen[(add-1)*8+j];
    // Make every committed ID, including bonuses at the edge, live.
    for(int j=0;j<add;j++)for(int k=0;k<8;k++)
        next[80+(state[0]+j)*8+k]=chosen[j*8+k];
}
for(uint j=idx;j<uint(state[0])*8;j+=32)next[80+j]=state[80+j];
threadgroup_barrier(mem_flags::mem_threadgroup);
uint old=metal::min(uint(last),col+uint(count));
device const int *p=target+(old*8+h)*2048;
device const uint *u=tape+(uint(state[2])*4+col)*32;
int pick=0,r=0;
if(col<uint(limit)){
    if(col<uint(stored)&&retain){
        pick=heads[old*8+h];r=ranks[old*8+h];
    }else{
        int a=int(u[8+h]>>8);
        pick=draw(p,uint(a));
        r=a-(pick?p[pick-1]:0);
    }
}
next[16+idx]=pick;next[48+idx]=r;
if(col<3)inputs[(col+1)*8+h]=col<uint(limit)?pick:2048;
