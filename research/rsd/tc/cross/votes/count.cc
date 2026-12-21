// Widths 4 and 8 recover the literal low word, 16 loses its orientation.
// Score one private counter per packet PC and native-equivalence class.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <cstring>
#include <cstdlib>
#include <algorithm>
#include <unordered_map>
using U=uint64_t;
unsigned key(unsigned pc,unsigned h,unsigned w,bool b) {
    unsigned row=(pc^(pc>>8)^(pc>>16)^(unsigned(b)<<7))&255;
    unsigned tag=(pc^(unsigned(b)<<8))&511;
    for(unsigned j=0;j<w;j++){
        row^=((h>>j)&1)<<(j%8);
        tag^=(((h>>j)^(h>>((j+1)%w)))&1)<<(j%9);
    }
    return row<<9|tag;
}
struct Counter {
    unsigned counts[2]{};
    int q[4]{0,1,2,3};
    void issue(unsigned taken,unsigned* mistakes){
        counts[taken]++;
        for(int i=0;i<4;i++){
            mistakes[i]+=((q[i]>=2)!=taken);
            q[i]=std::clamp(q[i]+(taken?1:-1),0,3);
        }
    }
};
struct Table {
    std::unordered_map<U,Counter> map;
    unsigned mistakes[4]{};
    unsigned lower() const {
        unsigned errs=0;
        for(const auto &it:map)errs+=std::min(it.second.counts[0],it.second.counts[1]);
        return errs;
    }
    void add(U k,unsigned y){map[k].issue(y,mistakes);}
};
struct Bank {
    Table table[3];
    unsigned matches=0,regular=0,win=0,active=0,overridden=0,vote_errors=0,active_errors=0;
};
U get(char *&c){
    assert(*c==' ');
    c++;auto start=c;
    U v=0;
    while(*c!=' ' && *c!='\n'){
        assert((*c>='0'&&*c<='9')||(*c>='a'&&*c<='f'));
        v=v*16+(*c<='9'?*c-'0':*c-'a'+10);c++;
    }
    assert(start!=c);
    return v;
}
int main(int argc,char **argv){
    assert(argc==2);bool repeat=atoi(argv[1]);
    char line[1024];Bank bank[3];unsigned n=0;
    while(fgets(line,sizeof(line),stdin)){
        if(strncmp(line,"Q ",2)){fputs(line,stderr);continue;}
        n++;
        char*cur=line+1;
        unsigned pc=get(cur);U h=get(cur);
        unsigned id=get(cur),flags=get(cur);
        U keys=get(cur);
        assert(*cur=='\n' && id<=5 && flags<=255);
        bool regular=flags&16,prev=flags&8,final=flags&2,taken=flags&1;
        for(unsigned j=0;j<3;j++){
            unsigned w=4<<j, mask=(1u<<w)-1;
            unsigned word=h&mask;
            bool eq=word==((h>>w)&mask),older=(h>>w)&1;
            unsigned raw=key(pc,word,w,false);
            assert(((keys>>(17*j))&131071)==key(pc,word,w,repeat&&eq));
            U context=(U(pc)<<18)|(raw<<1);
            auto &a=bank[j];
            a.table[0].add(context,taken);
            a.table[1].add(context|eq,taken);
            a.table[2].add(context|older,taken);
            a.matches+=eq;
            a.regular+=regular;
            if(regular && id==j+1){
                a.win++;a.active+=eq;
                a.overridden+=prev!=final;
                a.vote_errors+=prev!=taken;
                a.active_errors+=eq && prev!=taken;
            }
        }
    }
    for(unsigned j=0;j<3;j++){
        auto &a=bank[j];
        printf("%u,%u,%u,%u,%u,%u,%u,%u,%u",4<<j,n,a.matches,a.regular,a.win,a.active,
               a.overridden,a.vote_errors,a.active_errors);
        for(auto &v:a.table) {
            assert(v.lower()<=a.table[0].lower());
            printf(",%zu,%u",v.map.size(),v.lower());
            for(int k=0;k<4;k++){
                printf(",%u",v.mistakes[k]);
                assert(int64_t(v.mistakes[k])-a.table[0].mistakes[k]<=n/2);
            }
        }
        puts("");
    }
}
