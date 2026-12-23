// Compare instruction records and dependency edges against a full-layout reference.
// At most four distinct latest writers are observed. Zero denotes a live-in.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
using namespace std;
struct I{uint64_t pc;uint8_t br,taken,d[2],s[4];uint64_t a[6];};
static_assert(sizeof(I)==64);
using S=array<unsigned,4>;
S edges(const I&i,const unsigned *w){
    S a{};for(int k=0;k<4;k++)a[k]=w[i.s[k]];
    sort(a.begin(),a.end());fill(unique(a.begin(),a.end()),a.end(),0);sort(a.begin(),a.end());return a;
}
bool has(S a,unsigned x){return find(a.begin(),a.end(),x)!=a.end();}
int main(int argc,char**argv){
    assert(argc==3);FILE*f=fopen(argv[1],"rb"),*g=fopen(argv[2],"rb");assert(f&&g);
    unsigned w[256]{},n=0,chg=0,same=0,wrong=0,spurious=0;
    unsigned changed=0,correct=0,plus=0,minus=0,recovered=0,dropped=0,extra=0,lost=0;
    I r,t,u;
    while(fread(&r,64,1,stdin)){
        ++n;assert(fread(&t,64,1,f)&&fread(&u,64,1,g));
        for(auto p:{&t,&u})assert(!memcmp(&r,p,12)&&!memcmp(r.a,p->a,48));
        bool adjust=memcmp(r.s,t.s,4);
        bool exact=!memcmp(t.s,u.s,4);
        chg+=adjust;same+=adjust&&exact;wrong+=adjust&&!exact&&memcmp(r.s,u.s,4);spurious+=!adjust&&!exact;
        S a=edges(r,w),b=edges(t,w),c=edges(u,w);changed+=a!=b;correct+=a!=b&&b==c;
        for(auto x:b)if(x&&!has(a,x)){plus++;recovered+=has(c,x);}
        for(auto x:a)if(x&&!has(b,x)){minus++;dropped+=!has(c,x);}
        for(auto x:c)if(x&&!has(a,x)&&!has(b,x))extra++;
        for(auto x:b)if(x&&has(a,x)&&!has(c,x))lost++;
        for(auto x:r.d)if(x)w[x]=n;
    }
    assert(feof(stdin)&&fgetc(f)==EOF&&fgetc(g)==EOF);
    printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",n,chg,same,wrong,spurious,changed,correct,plus,recovered,minus,dropped,extra,lost);
}
