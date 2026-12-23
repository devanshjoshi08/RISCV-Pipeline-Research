// Force both address-late and data-late dependencies with unrelated live data.
typedef unsigned u32;
typedef unsigned long long u64;
__attribute__((noinline)) u32 scatter_read(u32*src,u32 n){
  u32* data=src+4096;
  volatile u32* slots=src+8192;
  u32 sum=0;
  for(u32 i=0;i<n;i++){
      u32 x=src[i];
      u64 j=(x&31),k=((x>>8)&7);
      u32 payload=data[(x>>12)&2047];
      slots[2*j]=payload;
      sum+=slots[2*j];
      slots[2*k+1]=payload;
      sum+=slots[2*(i&7)+1];
  }
  return sum;
}
__attribute__((noinline)) u32 delayed(u32*src,u32 n){
   u32* data=src+4096;
   volatile u32* out=src+8192;
   u32 sum=0;
   for(u32 i=0;i<n;i++){
      u32 j=src[i]&2047;
      u32 w=data[j];
      u32 v=data[(w>>8)&2047];
      out[0]=v;
      out[1]=v+1;
      sum+=out[0]+out[1];
      u32 a=(w>>16)&7;
      out[16+a]=v;
      sum+=out[16+(i&7)];
   }
   return sum;
}
// Same computation as delayed, forcing distinct loads and ALUs in x86.
static __attribute__((always_inline)) inline u32 load_word(volatile u32*p){
   u32 v;__asm__ volatile("movl (%1),%0":"=r"(v):"r"(p):"memory");return v;
}
__attribute__((noinline)) u32 delayed_split(u32*src,u32 n){
   u32* data=src+4096;
   volatile u32* out=src+8192;
   u32 sum=0;
   for(u32 i=0;i<n;i++){
      u32 j=src[i]&2047;
      u32 w=data[j];
      u32 v=data[(w>>8)&2047];
      out[0]=v;
      out[1]=v+1;
      sum+=load_word(out)+load_word(out+1);
      u32 a=(w>>16)&7;
      out[16+a]=v;
      sum+=load_word(out+16+(i&7));
   }
   return sum;
}
__attribute__((noinline)) u32 scatter_split(u32*src,u32 n){
  u32* data=src+4096;
  volatile u32* slots=src+8192;
  u32 sum=0;
  for(u32 i=0;i<n;i++){
      u32 x=src[i];
      u64 j=(x&31),k=((x>>8)&7);
      u32 payload=data[(x>>12)&2047];
      slots[2*j]=payload;
      sum+=load_word(slots+2*j);
      slots[2*k+1]=payload;
      sum+=load_word(slots+2*(i&7)+1);
  }
  return sum;
}
