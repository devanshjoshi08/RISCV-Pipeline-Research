#include "../../memory/cbp.h"
#include <iostream>
#include <unordered_set>
#include <map>
using namespace std;
int main(int ac,char**av){
    Reader f(av[1],160u<<20);Inst r;
    u64 count=atoi(av[4]),warm=atoi(av[5]),flags=0,inp=0,nz=0,total=0,only=0,chain=0,maxchain=0,follow=0,jumps=0;
    u64 mask=0,one=0,two=0,three=0;
    unordered_set<u64> sites;
    for(u64 i=0;i<count;i++){
        assert(f.next(r));if(i<warm)continue;
        bool read=find(r.src,r.src+r.nin,64)!=r.src+r.nin;
        bool made=false;
        if(read){inp++;if(r.type==3&&chain)jumps++;}
        for(int j=0;j<r.nout;j++)if(r.dst[j]==64){
            flags++;nz+=r.value[j]!=0;mask|=r.value[j];total+=read;
            if(read&&r.nout==1){made=true;only++;follow+=chain>0;sites.insert(r.pc);one+=r.nin==2;two+=r.nin==3;three+=r.nin>3;}
            chain=made?chain+1:0;maxchain=max(maxchain,chain);
        }
    }
    cout<<"name,type,roi,flags,sources,nonzero,flagmask,mixed,only,chain,jumps,maxchain,one,two,three,npc\n";
    cout<<av[2]<<','<<av[3]<<','<<count-warm;
    for(auto x:{flags,inp,nz,mask,total,only,follow,jumps,maxchain,one,two,three,(u64)sites.size()})cout<<','<<x;
    cout<<'\n';
}
