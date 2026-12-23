// One 256-thread group per proposed row. One subgroup per codebook.
// Generate a leaf partner when needed, then decide a single tree path.
uint idx=thread_position_in_grid.x;
uint row=idx/256,local=idx%256,h=local/32,lane=local%32;
if(row>=uint(state[3]-state[0])){if(!lane){heads[row*8+h]=0;tree[row*8+h]=0;}return;}
uint oldrow=metal::min(3u,row+uint(state[1]));
device const int *p=target+(row*8+h)*2048;
device const int *q=previous+(oldrow*8+h)*2048;
device const uint *u=tape+(uint(state[2])*4+row)*stride;
uint x=uint(state[16+row*8+h]);
uint a=weight(p,x),b=weight(q,x);
int y=int(x);
if(a<b){
    if(method==3)y=hierarchy(p,q,axis+h*4096,x,u+64+h*24,lane);
    else y=residual(p,q,u[h],u[8+h],lane);
}
threadgroup uint wins[32];
threadgroup int global_y[256];
if(method==2){
    // A strong bounded control. Up to 32 whole-vector proposals,
    // falling back to the tree on the event that every proposal fails.
    uint trial=local/8,axis_h=local%8;
    device const int *dist=target+(row*8+axis_h)*2048;
    device const int *other=previous+(oldrow*8+axis_h)*2048;
    int id=draw(dist,u[64+trial*9+axis_h]>>8);
    global_y[local]=id;
    uint d=weight(dist,id),v=weight(other,id);
    float logq=v==0?-10000.0f:metal::log(float(v)/float(d));
    logq+=metal::simd_shuffle_xor(logq,1);
    logq+=metal::simd_shuffle_xor(logq,2);
    logq+=metal::simd_shuffle_xor(logq,4);
    if(!axis_h)wins[trial]=uint(coin(u[64+trial*9+8])>metal::exp(metal::min(0.0f,logq)));
}
threadgroup float ell[16],rev[16];
threadgroup uint mask[16];
threadgroup int donor[8];
if(!lane){
    ell[8+h]=a==0?-10000.0f:metal::log(float(a)/float(b));
    rev[8+h]=a<b?float(weight(q,uint(y)))/float(weight(p,uint(y))):1.0f;
    mask[8+h]=a<b?(1u<<h):0u;
    donor[h]=y;
    bool keep=a>=b||coin(u[16+h])*float(b)<float(a);
    heads[row*8+h]=keep?int(x):y;
}
threadgroup_barrier(mem_flags::mem_threadgroup);
if(local==0){
    for(uint k=7;k>0;k--){
        uint left=2*k,right=left+1;
        float l=ell[left],r=ell[right];
        ell[k]=l+r;
        mask[k]=0;rev[k]=1;
        if(ell[k]>=0)continue;
        if(l>=0){
            mask[k]=mask[right];rev[k]=rev[right]*metal::exp(-l);
        }else if(r>=0){
            mask[k]=mask[left];rev[k]=rev[left]*metal::exp(-r);
        }else{
            float pu=metal::exp(l),pv=metal::exp(r);
            float b1=rev[left],b2=rev[right];
            float one=(1.0f-pu)*metal::max(0.0f,pv-b1)/metal::max(0x1p-24f,1.0f-b1);
            float two=(1.0f-pv)*metal::max(0.0f,pu-b2)/metal::max(0x1p-24f,1.0f-b2);
            float z=coin(u[24+k])*(1.0f-pu*pv);
            if(z<one){mask[k]=mask[left];rev[k]=b1/pv;}
            else if(z<one+two){mask[k]=mask[right];rev[k]=b2/pu;}
            else {mask[k]=mask[left]|mask[right];rev[k]=b1*b2;}
        }
    }
    uint changed=coin(u[32])<metal::exp(metal::min(0.0f,ell[1]))?0u:mask[1];
    int chosenTrial=-1;
    if(method==2&&changed)for(int j=0;j<32;j++)if(wins[j]){chosenTrial=j;break;}
    for(uint k=0;k<8;k++)tree[row*8+k]=chosenTrial>=0?global_y[chosenTrial*8+k]:(((changed>>k)&1)?donor[k]:state[16+row*8+k]);
}
