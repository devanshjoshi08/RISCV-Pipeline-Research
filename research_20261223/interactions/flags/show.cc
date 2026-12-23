#include "../../memory/cbp.h"
#include <iostream>
#include <map>
#include <string>
#include <deque>
using namespace std;
struct Visit {int n;Inst r;u64 src[8]{};int last[8]{};};
static void dump(const Visit&v){
    auto&r=v.r;
    printf("%d %llx op=%d",v.n,r.pc,r.type);
    if(r.load()||r.store())printf(" ea=%llx #=%d",r.ea,r.size);
    if(r.branch())printf(" taken=%d",r.taken);
    printf(" in");
    for(int i=0;i<r.nin;i++)printf(" %d:%llx@-%d",r.src[i],v.src[i],v.n-v.last[i]);
    printf(" out");
    for(int i=0;i<r.nout;i++)printf(" %d:%llx",r.dst[i],r.value[i]);
    printf("\n");
}
int main(int argc,char**argv){
    Reader f(argv[1],160u<<20);Inst r;
    u64 v[66]={};int last[66]={};
    deque<Visit> q;
    int printed=0,want=0;
    map<u64,int> sites;
    for(int n=1;n<=2400000;++n){
        assert(f.next(r));Visit a{n,r};
        bool rw=false;
        for(int i=0;i<r.nin;i++){
            a.src[i]=v[r.src[i]];a.last[i]=last[r.src[i]];
            rw|=r.src[i]==64;
        }
        for(int i=0;i<r.nout;i++)if(r.dst[i]!=65){v[r.dst[i]]=r.value[i];last[r.dst[i]]=n;}
        q.push_back(a);if(q.size()>9)q.pop_front();
        if(want){dump(a);--want;}
        if(n>400000&&rw&&r.nout==1&&r.dst[0]==64){
            sites[r.pc]++;
            if(printed<4&&(argc<3||strtoull(argv[2],0,16)==r.pc)){
                for(auto&entry:q)dump(entry);want=1;++printed;
            }
        }
    }
    for(auto [pc,num]:sites)if(num>1000)printf("%llx %d\n",pc,num);
}
