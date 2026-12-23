// Independent operation and address sources. First form reads its destination again as an index.
typedef unsigned long long u64;
typedef unsigned u32;
__attribute__((noinline))u64 fused(u32*src,u32 n){
  u64 total=0;
  for(u64 i=0;i<n;i++){
     u64 x=src[i]&255,y=total,idx=i;
     __asm__ volatile(
       "addq (%[b],%[x],8),%[x]\n\t"
       "addq (%[b],%[i],8),%[y]\n\t"
       "adcq 8(%[b],%[i],8),%[y]\n\t"
       "imulq $9,(%[b],%[i],8),%[i]\n\t"
       : [x]"+&r"(x),[y]"+&r"(y),[i]"+&r"(idx) : [b]"r"(src) : "cc","memory");
     total+=x+y+idx;
  }
  return total;
}
