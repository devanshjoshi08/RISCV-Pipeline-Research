from pathlib import Path
s=Path('m5persist.cc').read_text()
a=s.index('      while(ready.')
b=s.index('      done.store',a)
s=s[:a]+r'''      U seen;
      do{seen=ready.load(mode==1?memory_order_seq_cst:mode==2?memory_order_relaxed:memory_order_acquire);}while(seen!=i+b);
      if constexpr(mode==2)atomic_thread_fence(memory_order_acquire);
      if constexpr(mode==3)atomic_thread_fence(memory_order_seq_cst);
      if constexpr(mode==4)asm volatile("isb":::"memory");
      if constexpr(mode==5)asm volatile(".rept 32\nnop\n.endr":::"memory");
      U*r=p;
      if constexpr(mode==6){
         U sel;asm volatile("lsr %x0,%x1,#31":"=r"(sel):"r"(seen));r+=sel;
      }
      if constexpr(mode<=6)for(int j=0;j<8;j++)s+=r[j];
      if constexpr(mode==7||mode==9||mode==10){
         for(int j=0;j<8;j+=2){
            U a,c;
            if constexpr(mode==7)asm volatile("ldp %x0,%x1,[%2]":"=r"(a),"=r"(c):"r"(p+j):"memory");
            if constexpr(mode==9)asm volatile("ldp %d0,%d1,[%2]":"=w"(a),"=w"(c):"r"(p+j):"memory");
            if constexpr(mode==10)asm volatile("ldr %x0,[%2]\nldr %x1,[%2,#8]":"=&r"(a),"=r"(c):"r"(p+j):"memory");
            s+=a+c;
         }
      }
      if constexpr(mode==8||mode==11){
         for(int j=0;j<8;j+=2){
           uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p+(mode==8?j:(j+4)%8)):"memory");
           s+=a[0]+a[1];
         }
      }
      if constexpr(mode>=12){
         int k=(mode-12)*2;
         for(int j=0;j<8;j+=2){
            if(j==k){
               uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p+j):"memory");
               s+=a[0]+a[1];
            }else{
               U a,c;
               asm volatile("ldr %x0,[%2]\nldr %x1,[%2,#8]":"=&r"(a),"=r"(c):"r"(p+j):"memory");
               s+=a+c;
            }
         }
      }
'''+s[b:]
a=s.index(' assert(sum==')
b=s.index(' for(int off:offsets)printf',a)
s=s[:a]+' assert(sum==16*(8*v+28*(warm+N)));\n'+s[b:]
s=s.replace('mode?mode+3:kind','mode').replace('j<8;j++)cases','j<16;j++)cases').replace('t<12','t<10')
a=s.index('={run<');b=s.index('};',a)
s=s[:a]+'={'+','.join('run<1,%d>'%i for i in range(16))+s[b:]
Path('m5control.cc').write_text(s)
