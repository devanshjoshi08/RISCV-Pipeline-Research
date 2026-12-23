// Small, self-contained user-space computation kernels for role calibration.
// Deliberately no external data, library, privileged or OS instructions.
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned u32;
typedef unsigned long long u64;
typedef struct {u32 id,score,left,right;u64 sum;} Record;
#define NOINLINE __attribute__((noinline))
static NOINLINE void exchange(Record*a,Record*b){
   Record t=*a;*a=*b;*b=t;
}
static NOINLINE void down(Record*a,u32 count,u32 j){
    while(2*j+1<count){
       u32 k=2*j+1;
       if(k+1<count&&a[k+1].score>a[k].score)k++;
       if(a[k].score<=a[j].score)return;
       exchange(a+j,a+k);j=k;
    }
}
NOINLINE u32 heapsort(Record*a,u32 n){
   for(u32 j=n/2;j>0;j--)down(a,n,j-1);
   for(u32 j=n;j>1;j--){exchange(a,a+j-1);down(a,j-1,0);}
   return a[n/2].score;
}
NOINLINE u32 scatter(u32*src,u32 n){
   u32* bins=src+4096;u32* records=src+8192;u16* depth=(u16*)(src+16384);
   u32 j=0,total=0;
   for(u32 i=0;i<n;i++){
      u32 key=src[i],b=(key&255),slot=(key>>8)&2047;
      u32 old=bins[b];
      records[2*slot]=old;
      records[2*slot+1]=key;
      bins[b]=slot;
      depth[b]=(u16)(depth[b]+1);
      j+=(old==slot);
      total+=records[(slot^(old&2047))<<1];
   }
   return total+j;
}
NOINLINE u32 merge(u32*src,u32 n){
   u32* out=src+8192;
   u32 step=1;
   while(step<n){
      for(u32 p=0;p<n;p+=step*2){
         u32 j=p,k=p+step,m=p+2*step,d=p;
         while(j<p+step&&k<m){
           if(src[j]<=src[k])out[d++]=src[j++];
           else out[d++]=src[k++];
         }
         while(j<p+step)out[d++]=src[j++];
         while(k<m)out[d++]=src[k++];
      }
      u32* tmp=src;src=out;out=tmp;step*=2;
   }
   return src[n/2];
}
NOINLINE u32 packed(u32*src,u32 n){
   u8* flags=(u8*)(src+8192);u16* half=(u16*)(src+16384);
   u64* rows=(u64*)(src+32768);
   for(u32 i=0;i<n;i++){
     u32 v=src[i],j=(v&1023);
     flags[j]=(u8)v;half[j]=(u16)(v>>10);
     rows[j]=(u64)v<<17|i;
     src[i]=flags[(j+1)&1023]+half[(j+1)&1023];
   }
   return src[n-1];
}
// Exercise distinct source roles, duplicate IDs and literal payloads.
NOINLINE u32 shapes(u32*src,u32 n){
   u8* dst=(u8*)(src+8192);u32 tally=0;
   for(u64 i=0;i<n;i++){
     u64 j=src[i]&255;
     u8* loc=dst+64*j;
     u64 val=((u64)src[i]<<32)+i;
     __asm__ volatile(
       "movq %[v],(%[p])\n\t"
       "movq %[p],8(%[p])\n\t"
       "movl %[k],16(%[p])\n\t"
       "movw %w[v],20(%[p])\n\t"
       "movw $17493,22(%[p])\n\t"
       "movq $-1,24(%[p])\n\t"
       "movq %[v],40960(%[b],%[j],8)\n\t"
       "movl %k[j],49152(%[b],%[j],4)\n\t"
       "movw %w[v],57344(%[b],%[j],2)\n\t"
       "movl $1,61440(%[b],%[j],4)\n\t"
       "movl %k[v],69632(%[b],%[j],1)\n\t"
       :
       : [v] "r"(val),[p] "r"(loc),[b] "r"(dst),[j] "r"(j),[k] "r"((u32)i)
       : "memory");
     tally+=((u32*)loc)[0];
   }
   return tally;
}
