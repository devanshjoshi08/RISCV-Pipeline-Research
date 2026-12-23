from pathlib import Path
s=Path('m5trail.cc').read_text()
s=s.replace('0,32,64,96,128,160,192,224,256,320,384','0,16,32,48,56,64,72,80,96,112,128').replace('nm=6','nm=15')
a=s.index('    uint64x2_t a;')
b=s.index('    ack.store',a)
s=s[:a]+r'''    constexpr int style=m/3, what=m%3;
    uint64x2_t a{};U addr=dep;
    if constexpr(what==0)asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p):"memory");
    if constexpr(style==0){
       asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(addr):"i"(n):"memory");
    }
    if constexpr(style==1){
       asm volatile(".rept %c1\nnop\n.endr\nsub %x0,%x0,#0":"+r"(addr):"i"(n):"memory");
    }
    if constexpr(style==2){
       asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\n.rept %c2\nnop\n.endr\nsub %x0,%x0,#%c1":"+r"(addr):"i"(n),"i"(128-n):"memory");
    }
    if constexpr(style==3){
       constexpr U mul=3,inv=0xaaaaaaaaaaaaaaabULL;
       static_assert(mul*inv==1);
       asm volatile(".rept %c1\nmul %x0,%x0,%x2\nmul %x0,%x0,%x3\n.endr":"+&r"(addr):"i"(n/2),"r"(mul),"r"(inv):"memory");
    }
    if constexpr(style==4){
       U a1=dep,a2=dep,a3=dep;
       asm volatile(".rept %c4\nadd %x0,%x0,#1\nadd %x1,%x1,#1\nadd %x2,%x2,#1\nadd %x3,%x3,#1\n.endr\nsub %x0,%x0,#%c4":"+&r"(addr),"+&r"(a1),"+&r"(a2),"+&r"(a3):"i"(n/4):"memory");
    }
    asm volatile("add %x0,%x1,%x2,lsr #32":"=r"(addr):"r"(p),"r"(addr):"memory");
    if constexpr(what==0)asm volatile("ldrb wzr,[%0,#15]"::"r"(addr):"memory");
    if constexpr(what==1)asm volatile("ldr %q0,[%1]":"=w"(a):"r"(addr):"memory");
    if constexpr(what==2){
       U h;asm volatile("ldr %x0,[%1,#8]":"=r"(h):"r"(addr):"memory");s+=h;
    }else s+=a[0]+a[1];
'''+s[b:]
s=s.replace('   if(m==5&&k)continue;','')
s=s.replace('assert(sum==jobs.size()*(2*v+13*(warm+N)));','assert(sum==jobs.size()/3*(5*v+33*(warm+N)));')
s=s.replace('520392','529930')
Path('m5cost.cc').write_text(s)
