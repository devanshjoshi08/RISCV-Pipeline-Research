// Tally 32-bank training contexts, irrespective of provider selection.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <unordered_map>
#include <array>
#include <algorithm>
using U=uint64_t;
struct Counts {
    unsigned n[2]{}, contexts{};
    void merge(const Counts &b) {
        n[0]+=b.n[0]; n[1]+=b.n[1]; contexts+=b.contexts;
    }
    unsigned size() const { return n[0]+n[1]; }
    unsigned floor() const { return std::min(n[0],n[1]); }
};
using Map=std::unordered_map<U,Counts>;
static U hexval(const char *p,int n){
    U v=0;
    while(n--){
        char c=*p++;
        assert((c>='0' && c<='9') || (c>='a' && c<='f'));
        v=v*16+(c>='a'?c-'a'+10:c-'0');
    }
    return v;
}
unsigned key(unsigned pc,unsigned v) {
    unsigned r=(pc^(pc>>8)^(pc>>16)^v^(v>>8)^(v>>16)^(v>>24))&255;
    unsigned d=v^((v>>1)|(v<<31));
    return (((pc^d^(d>>9)^(d>>18)^(d>>27))&511)<<8)|r;
}
unsigned view(unsigned x, unsigned d, int mode) {
    if(mode==0)return x;
    if(mode==1)return x^0x60000000u;
    if(mode==3 || mode==4)d=(d&27)|((d&4)<<5);
    return x^((0x60|d)<<24);
}
int main(){
    static_assert(sizeof(unsigned)==4);
    char line[2048];
    Map eligible,other;
    unsigned total=0,active=0;
    while(fgets(line,sizeof(line),stdin)){
        if(strncmp(line,"C ",2)){
            fputs(line,stderr);
            continue;
        }
        assert(strlen(line)==37 && line[35]>='0' && line[35]<='1' && line[36]=='\n');
        unsigned pc=hexval(line+2,8),row=hexval(line+28,2),tag=hexval(line+31,3),t=line[35]-'0';
        U h=hexval(line+11,16);
        unsigned x=h;
        total++;
        if((x>>12)==(x&0xfffff)){
            unsigned n=32;
            while(n<63 && ((h>>n)^(h>>(n-12)))%2==0)n++;
            unsigned d=63-n;
            assert(key(pc,view(x,d,2))==(tag<<8|row));
            Counts &v=eligible[(U(pc)<<17)|((x&4095)<<5)|d];
            v.n[t]++;
            v.contexts=1;
            active++;
        }else{
            unsigned k=key(pc,x);
            assert(k==(tag<<8|row));
            other[k].n[t]++;
        }
    }
    unsigned exact=0,nonperiodic=0;
    for(auto &e:eligible)exact+=e.second.floor();
    for(auto &e:other)nonperiodic+=e.second.floor();
    for(int m=0;m<6;m++){
        Map local,global;
        for(auto &e:eligible){
            unsigned pc=e.first>>17,d=e.first&31,z=(e.first>>5)&4095;
            unsigned x=z|(z<<12)|(z<<24);
            unsigned k=key(pc,view(x,d,m))^((m==4 && (x&1))?256:0);
            if(m==5)k^=((x&1)|((d&4)>>1))<<8;
            local[(U(pc)<<17)|k].merge(e.second);
            global[k].merge(e.second);
        }
        unsigned collided=0,affected=0,ambiguous=0,local_min=0,mixed=0,shared=0,pooled=0;
        unsigned combined=nonperiodic;
        for(auto &e:local){
            auto &v=e.second;
            if(v.contexts>1){
                collided++;
                affected+=v.size();
                ambiguous+=v.floor()>0;
            }
            local_min+=v.floor();
        }
        for(auto &e:global){
            Counts v=e.second;
            pooled+=v.floor();
            auto j=other.find(e.first);
            if(j!=other.end()){
                mixed++;
                shared+=v.size();
                combined-=j->second.floor();
                v.merge(j->second);
            }
            combined+=v.floor();
        }
        assert(combined>=pooled+nonperiodic && pooled>=local_min && local_min>=exact);
        if(m>=4)assert(local.size()==eligible.size() && local_min==exact);
        printf("%d,%u,%u,%zu,%zu,%u,%u,%u,%u,%u,%zu,%u,%u,%u,%u,%u\n",m,total,active,eligible.size(),
            local.size(),collided,affected,ambiguous,exact,local_min,global.size(),pooled,mixed,shared,nonperiodic,combined);
    }
}
