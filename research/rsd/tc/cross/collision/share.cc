// Same service order as votes, with a separate table for each identity model.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <unordered_map>
using Word=uint64_t;
struct Cell {
    int state[4]={0,1,2,3};
    unsigned count[2]{};
};
struct Model {
    std::unordered_map<Word,Cell> cells;
    unsigned wrong[4]{};
    void request(Word k,int y){
        auto& c=cells[k];
        c.count[y]++;
        for(int i=0;i<4;i++){
            wrong[i]+=(c.state[i]>1)!=y;
            c.state[i]=std::clamp(c.state[i]+2*y-1,0,3);
        }
    }
    void emit() const {
        unsigned minimum=0;
        for(auto const& e:cells)minimum+=std::min(e.second.count[0],e.second.count[1]);
        printf(",%zu,%u",cells.size(),minimum);
        for(auto x:wrong)printf(",%u",x);
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    const bool q=argv[1][0]=='1';
    Model tables[3][8][2];
    char line[512];
    unsigned n=0;
    while(fgets(line,sizeof line,stdin)){
        if(strncmp(line,"Q ",2)) continue;
        unsigned pc,bank,flags;unsigned long long h,keys;
        assert(sscanf(line,"Q %x %llx %x %x %llx",&pc,&h,&bank,&flags,&keys)==5);
        assert(bank<=5 && flags<=255);
        n++;
        for(unsigned i=0;i<3;i++){
            unsigned w=4<<i,mask=(1u<<w)-1,word=h&mask;
            bool e=word==((h>>w)&mask),u=h>>w&1,d=(h^(h>>1))&1;
            unsigned row=(pc^(pc>>8)^(pc>>16)^word^(word>>8))&255;
            unsigned diff=word^(word>>1)^((word&1)<<(w-1));
            unsigned tag=(pc^diff^(diff>>9))&511;
            unsigned raw=(row<<9)|tag;
            constexpr unsigned r=1u<<16,t=256;
            unsigned mod[]={0,(r|t)*e,(r|t)*u,r*e,t*e,r*u+t*e,(r|t)*d,
                            i==2?unsigned(word&1)+2*e:(r|t)*e};
            assert((raw^mod[q])==((keys>>(17*i))&131071));
            for(unsigned k=0;k<8;k++){
                unsigned key=raw^mod[k];
                tables[i][k][0].request((Word(pc)<<17)|key,flags&1);
                tables[i][k][1].request(key,flags&1);
            }
        }
    }
    const char* modes[]={"raw","repeat","older","row","tag","two","placebo","orient"};
    for(unsigned i=0;i<3;i++)for(unsigned k=0;k<8;k++){
        printf("%u,%s,%u",4<<i,modes[k],n);
        for(auto& table:tables[i][k])table.emit();
        puts("");
    }
}
