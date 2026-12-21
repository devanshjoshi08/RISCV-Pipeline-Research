// Compare the architectural stream of two differently scheduled replays.
// Emit all scored mistakes in the second run. Index by architectural ordinal.
#include "../frontier/timing.hpp"
int main(int argc,char **argv){
    assert(argc==2);
    FILE *orig=fopen(argv[1],"rb");
    assert(orig);
    Event e,a;I arch=0,cond=0,bad=0,wp=0,pieces=0;
    while(fread(&e,sizeof e,1,stdin)){
        assert(fread(&a,sizeof a,1,orig)==1);
        assert(a.pc==e.pc&&a.addr==e.addr);
        assert(((a.fields^e.fields)&~(U(1)<<51))==0);
        arch+=e.end();pieces++;
        if(e.kind()!=3||arch<=400000)continue;
        assert(e.end()&&e.ex()>e.fetch());
        cond++;
        if(e.cost){
            assert(e.cost>=e.ex()-e.fetch());
            bad++;wp+=e.cost;
            printf("%u,%llu,%u,%u\n",arch,(unsigned long long)e.pc,e.ex()-e.fetch(),I(e.cost));
        }
    }
    assert(feof(stdin)&&getc(orig)==EOF&&arch==2400000);
    fprintf(stderr,"%u %u %u %u\n",pieces,cond,bad,wp);
}
