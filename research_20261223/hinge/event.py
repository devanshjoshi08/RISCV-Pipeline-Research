"""Single-request pulses. Every observer operation still issues on a valid address."""
from pathlib import Path
p=Path(__file__).parent
s=(p/'third.cc').read_text()
a=s.index('constexpr int deltas')
b=s.index('constexpr int nw')
s=s[:a]+'''constexpr int deltas[]={0,16,32,64,160};
constexpr int lags[]={144,216,240,256,-216};
constexpr int deadline[]={0,480};
constexpr const char* hints[]={"nop","read","L1","L2","own"};
constexpr U masks[]={0x00,0x01,0x11,0x33,0x17,0xfe,0xff};
'''+s[b:]
s=s.replace('U*probe,U base,U prev','U*probe,U mask,U base,U prev')
s=s.replace('        U x=v;', '''        U* dest;
        U x=v;
        asm volatile("and %0,%1,#7\\n lsr %0,%2,%0\\n tst %0,#1\\n csel %0,%3,%4,ne"
            :"=&r"(dest):"r"(v),"r"(mask),"r"(probe+1),"r"(probe+8):"cc","memory");''')
s=s.replace('"r"(probe):"memory"','"r"(dest):"memory"')
s=s.replace('struct Timing{double ns=0;int hits=0;unsigned a0=0,a1=0;};','''struct Timing{double ns=0;unsigned a0=0,a1=0;
    unsigned hits[8]{},polls[8]{}; long long nanos[8]{};
};''')
s=s.replace('template<int w> __attribute__','template<int w,int stamp> __attribute__')
s=s.replace('    t.a0=cpu();','    t.a0=cpu();Clock::time_point before;')
s=s.replace('if(k==base+warm+1){t.hits=0;start=Clock::now();}','if(k==base+warm+1)before=start=Clock::now();')
s=s.replace('        t.hits+=count==1;', '''        if(k>base+warm){
            int phase=k&7;
            if constexpr(stamp){
                auto curr=Clock::now();
                t.nanos[phase]+=chrono::duration_cast<chrono::nanoseconds>(curr-before).count();
                before=curr;
            }
            t.hits[phase]+=count==1;t.polls[phase]+=count;
        }''')
s=s.replace('using P=U(*)(U*,U*,U,U,Obs&);','using P=U(*)(U*,U*,U,U,U,Obs&);')
s=s.replace('client<deadline[J]>','client<deadline[J%2],int(J/2)>').replace('sequence<size(deadline)>','sequence<2*size(deadline)>')
s=s.replace('for(int l=0;l<2;l++)','for(int l=0;l<int(size(masks));l++)')
s=s.replace('ack+(j.layout?8:1),i*steps','ack,masks[j.layout],i*steps')
s=s[:s.index('    puts("trial')]+r'''    puts("trial,mask,lag,wait,op,poll,stamp,ns,coverage,a0,a1,b0,b1,c0,c1,h0,h1,h2,h3,h4,h5,h6,h7,p0,p1,p2,p3,p4,p5,p6,p7,t0,t1,t2,t3,t4,t5,t6,t7");
    constexpr int per=n/8;
    for(size_t i=0;i<jobs.size();i++){
        auto j=jobs[i];
        printf("%d,%d,%d,%d,%s,%d,%d,%.5f,%.5f,%u,%u,%u,%u,%u,%u",
            j.t,int(masks[j.layout]),lags[j.w],deltas[j.p%nw],hints[j.p/nw],deadline[j.c%2],j.c/2,a[i].ns,
            double(o[i].count)/n,a[i].a0,a[i].a1,b[i].b0,b[i].b1,o[i].c0,o[i].c1);
        for(auto value:a[i].hits)printf(",%.4f",value/double(per));
        for(auto value:a[i].polls)printf(",%.4f",value/double(per));
        for(auto value:a[i].nanos)printf(",%.4f",value/double(per));
        putchar('\n');
    }
}
'''
(p/'event.cc').write_text(s)
