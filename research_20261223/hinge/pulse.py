from pathlib import Path
p=Path(__file__).parent
s=(p/'quiet.cc').read_text()
head=s[:s.index('constexpr int dst')]
body=s[s.index('static unsigned cpu'):s.index('struct Stats')]
tail=s[s.index('using R='):]
s=head+r"""
constexpr int dst[]={0,144,192,216,240,256};
constexpr int waits[]={0,128,192,224,256,280,296,304,312,320,328,336,344,352,360,368,376,384,392,400,408,416,424,432,440,448};
constexpr const char* kinds[]={"none","ack","ack8","ack64","adj128","far512","acquire","L1","L2","owner","L1_64","L1_128"};
constexpr int nd=size(dst),nw=size(waits),nk=size(kinds),deadline=464;
"""+body+r"""
struct Stats{double ns;U spins,first,old;};
template<int w,int op> __attribute__((noinline)) Stats send(U*req,U*ack,U origin){
    U polls=0,success=0,prior=origin,obsolete=0;Clock::time_point start;
    for(U k=origin+1;k<=origin+steps;k++){
        if(k==origin+warm+1){polls=success=obsolete=0;start=Clock::now();}
        U word=prior+1;
        asm volatile("stlr %0,[%1]"::"r"(word),"r"(req):"memory");
        U v,r,base,one=0;
        asm volatile("dsb ish\n ldr %0,[%2]\n"
                     ".rept %c3\n add %0,%0,#1\n.endr\n"
                     "add %1,%4,%0,lsr #32"
                     :"=&r"(r),"=&r"(base):"r"(req),"i"(w),"r"(ack):"memory");
        if constexpr(op==0)asm volatile("nop"::"r"(base):"memory");
        if constexpr(op==1)asm volatile("ldr %0,[%1]":"=r"(one):"r"(base):"memory");
        if constexpr(op==2)asm volatile("ldr %0,[%1,#8]":"=r"(one):"r"(base):"memory");
        if constexpr(op==3)asm volatile("ldr %0,[%1,#64]":"=r"(one):"r"(base):"memory");
        if constexpr(op==4)asm volatile("ldr %0,[%1,#128]":"=r"(one):"r"(base):"memory");
        if constexpr(op==5)asm volatile("ldr %0,[%1,#512]":"=r"(one):"r"(base):"memory");
        if constexpr(op==6)asm volatile("ldapr %0,[%1]":"=r"(one):"r"(base):"memory");
        if constexpr(op==7)asm volatile("prfm pldl1keep,[%0]"::"r"(base):"memory");
        if constexpr(op==8)asm volatile("prfm pldl2keep,[%0]"::"r"(base):"memory");
        if constexpr(op==9)asm volatile("prfm pstl1keep,[%0]"::"r"(base):"memory");
        if constexpr(op==10)asm volatile("prfm pldl1keep,[%0,#64]"::"r"(base):"memory");
        if constexpr(op==11)asm volatile("prfm pldl1keep,[%0,#128]"::"r"(base):"memory");
        asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n"
                     "add %0,%2,%0,lsr #32"
                     :"+&r"(r):"i"(deadline-w),"r"(ack):"memory");
        U s=0;
        asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b"
          :"=&r"(v),"+&r"(s):"r"(r),"r"(word):"cc","memory");
        polls+=s;success+=s==1;prior=v;
        if constexpr(op==1||op==6){
            obsolete+=(one==word-1);
            assert(one==word||one==word-1);
        }else if constexpr(op>=2&&op<=5)assert(one==0);
    }
    double ns=chrono::duration<double,nano>(Clock::now()-start).count()/n;
    return {ns,polls,success,obsolete};
}
"""+tail
s=s.replace('send<waits[J]>','send<waits[J%nw],J/nw>').replace('make_index_sequence<nw>', 'make_index_sequence<nw*nk>').replace('i<nd*3','i<nd*2').replace('j<nw;j++','j<nw*nk;j++')
s=s.replace('rx[j.i]','rx[j.i<nd?j.i:j.i+nd]').replace('wait,ns,polls,hit,r0','wait,pulse,ns,polls,hit,stale,r0')
s=s.replace('%d,%d,%d,%d,%.5f','%d,%d,%d,%d,%s,%.5f,%.5f').replace('waits[j.j],','waits[j.j%nw],kinds[j.j/nw],').replace('first)/n,j.r0','first)/n,double(j.a.old)/n,j.r0')
s=s.replace('constexpr int warm=96,n=1024','constexpr int warm=96,n=768')
(p/'pulse.cc').write_text(s)
