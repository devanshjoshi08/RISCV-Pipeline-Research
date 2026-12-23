// Alternative x86 form judgments. These functions touch only the emulator's data buffer.
typedef unsigned long long u64;
typedef unsigned int u32;
typedef unsigned char u8;
__attribute__((noinline)) u32 byteorder(u32*src,u32 n){
   u8* base=((u8*)src)+65536;
   for(u64 i=0;i<n;i++){
       u64 j=(u64)(src[i]&7)<<16;
       u64 val=src[i];
       __asm__ volatile(
          "movbe %k[j],(%[b],%[j],1)\n\t"
          "movbe %w[v],8(%[b],%[j],1)\n\t"
          "movbe %q[j],16(%[b],%[j],1)\n\t"
          "movbe %k[v],24(%[b],%[j],1)\n\t"
          "movbe %q[v],32(%[b],%[j],1)\n\t"
          "movbe %q[j],0x410040(,%[j],1)\n\t"
          : : [v]"r"(val),[j]"r"(j),[b]"r"(base) : "memory");
   }
   return src[0];
}
__attribute__((noinline)) u32 repeated(u32*src,u32 n){
   u8* base=((u8*)src)+65536;
   for(u64 i=0;i<n;i++){
       u64 j=src[i]&255;
       u64 val=src[i];
       __asm__ volatile(
          "movq %[j],0x430000(%[j],%[j],1)\n\t"
          "movq %[j],0x434000(%[j],%[j],2)\n\t"
          "movq %[j],0x438000(%[j],%[j],4)\n\t"
          "movq %[j],0x43c000(%[j],%[j],8)\n\t"
          "movw %w[v],0x440000(%[j],%[j],1)\n\t"
          "movl %k[v],0x444000(%[j],%[j],2)\n\t"
          "movl %k[v],0x448000(%[j],%[j],4)\n\t"
          "movq %[v],0x44c000(%[j],%[j],8)\n\t"
          "movq %[b],16(%[b],%[j],8)\n\t"
          : : [v]"r"(val),[j]"r"(j),[b]"r"(base) : "memory");
   }
   return src[0];
}
// High input bits vary while low 16 effective-address bits remain unchanged.
// A direct-data-only solver can be silently wrong for this instruction.
__attribute__((noinline)) u32 byteorder_single(u32*src,u32 n){
   u8* base=((u8*)src)+65536;
   for(u64 i=0;i<n;i++){
       u64 j=(u64)(src[i]&7)<<16;
       __asm__ volatile("movbe %k[j],(%[b],%[j],1)" :: [j]"r"(j),[b]"r"(base) : "memory");
   }
   return src[0];
}
