from pathlib import Path
p=Path(__file__).parent
s=(p/'stream.cc').read_text()
s=s.replace('constexpr int delay[]={0,96,192,272,336,400,464,528,608,704,832,992,1216};','constexpr int delay[]={0};')
s=s.replace('static int64_t supplier','template<int d> static int64_t supplier').replace('".rept 200\\n add %0,%0,#1\\n.endr":"+r"(x)','".rept %c1\\n add %0,%0,#1\\n.endr\\n sub %0,%0,#%c1\\n add %0,%0,#200":"+r"(x):"i"(d)')
s=s.replace('static void first(','''constexpr int add[]={-1,0,64,128,160,200,240,320,400};
constexpr Supplier sched[]={nullptr,supplier<0>,supplier<64>,supplier<128>,supplier<160>,supplier<200>,supplier<240>,supplier<320>,supplier<400>};
static void first(''')
s=s.replace('for(int work:{0,1})for(int s:{0,8,56}){','for(int work=0;work<int(size(add));work++)for(int s:{0,56})for(int shift=0;shift<8;shift++){')
s=s.replace('int((t+seed)%4)*32','(int((t*17+seed)%48)*256+shift*32)')
s=s.replace('Supplier f=z.work?supplier:nullptr;','Supplier f=sched[z.work];')
s=s.replace('expect[z.stream][z.work]','expect[z.stream][bool(z.work)]').replace('z.length,z.work,z.side','z.length,add[z.work],z.side')
(p/'layout.cc').write_text(s)
