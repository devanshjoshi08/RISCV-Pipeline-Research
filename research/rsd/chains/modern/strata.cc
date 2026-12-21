#include "../frontier/timing.hpp"
#include <map>
#include <tuple>
#include <string>
using Stratum=std::tuple<U,bool,I>;
struct Data {
    I total=0,stockLate=0,stock=0;
    I large=0;
    I other[5]{},pair[5]{},actual[5]{};
};
int main(int argc,char **argv){
    assert(argc==7);
    I arch=0;
    std::vector<I> at(2400001);
    for(int j=1;j<argc;j++){
        FILE *f=fopen(argv[j],"r");
        assert(f);
        I id,duration,cost;
        unsigned long long pc;
        while(fscanf(f,"%u,%llu,%u,%u",&id,&pc,&duration,&cost)==4){
            assert(id>400000&&id<at.size());
            at[id]|=1u<<(j-1);
        }
        assert(feof(f));fclose(f);
    }
    Event e;
    std::map<Stratum,Data> prefix,phase;
    while(fread(&e,sizeof e,1,stdin)){
        arch+=e.end();
        if(arch<=400000||e.kind()!=3)continue;
        assert(e.end());
        for(int block=0;block<2;block++){
            Data &r=(block?phase:prefix)[{e.pc,(e.fields>>52)&1,block?(arch-400001)/65536:0}];
            r.total++;
            I late=e.ex()-e.fetch()>=32?e.cost:0;
            r.stockLate+=late;
            r.stock+=e.cost!=0;
            r.large+=at[arch]&1;
            for(int j=0;j<5;j++){
                I a=(at[arch]>>(j+1))&1;
                r.other[j]+=a;
                r.pair[j]+=a&(at[arch]&1);
                if(a&(at[arch]&1))r.actual[j]+=late;
            }
        }
    }
    assert(arch==2400000&&feof(stdin));
    for(int block=0;block<2;block++){
        for(const auto &entry:(block?phase:prefix)){
            const auto &r=entry.second;
            printf("%d %u %u %u %u",block,r.total,r.stockLate,r.stock,r.large);
            for(int j=0;j<5;j++)printf(" %u %u %u",r.other[j],r.pair[j],r.actual[j]);
            puts("");
        }
    }
}
