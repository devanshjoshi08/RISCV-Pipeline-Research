// Join unchanged passive observer output to retirement by one-based ordinal.
#include <cstdio>
#include <cstdint>
#include <cassert>
using U=uint32_t;
struct Trace {U pc,word,next,rd,value,flags;};
struct Tick {U n,rn,ag,addr,sel,wb,ex,err,ret,a,b;};
struct Producer {Tick t; bool load;};
int main(int argc,char** argv) {
    assert(argc==3);
    FILE* ticks=fopen(argv[1],"rb"),*miss=fopen(argv[2],"r");
    assert(ticks&&miss);
    Trace e{};
    Producer reg[32]{};
    U n=0, ord=0, pc=0, direct=0;
    int w=fscanf(miss,"%u %u",&ord,&pc);
    while(fread(&e,sizeof e,1,stdin)) {
        ++n;
        U op=e.word&127, a=e.word>>15&31, b=e.word>>20&31;
        Tick t{};
        if(e.rd||op==99)
            assert(fread(&t,sizeof t,1,ticks)==1&&t.n==n&&t.rn<=t.ret);
        bool err=w==2&&ord+1==n;
        if(err) {
            assert(e.pc==pc&&op==99);
            w=fscanf(miss,"%u %u",&ord,&pc);
        }
        if(op==99) {
            assert(!e.rd&&t.err==err&&t.ex<t.ret);
            auto valid=[&](U id){return reg[id].load&&n-reg[id].t.n<=32;};
            if(valid(a)||valid(b)){
                bool right=valid(b)&&(!valid(a)||reg[b].t.n>reg[a].t.n);
                U other=right?a:b;
                Tick l=reg[right?b:a].t;
                assert(l.ag&&l.sel+1==l.wb&&l.wb<=t.ex);
                direct++;
                if(err) printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
                    n,e.pc,l.n,l.sel,l.wb,t.rn,reg[other].t.wb,t.ex,other,right?t.a:t.b);
            }
        }
        if(e.rd) {
            assert(e.rd<32);
            reg[e.rd]={t,op==3};
        }
    }
    assert(feof(stdin)&&w==EOF&&fgetc(ticks)==EOF);
    fprintf(stderr,"%u %u\n",n,direct);
}
