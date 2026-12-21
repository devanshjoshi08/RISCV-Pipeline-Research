// Rebuild operand-ready timing with per-source zero guards and compare to simulator timing.
#include <array>
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <algorithm>
using U=uint64_t;
struct Row {U pc,fields,addr,val,time,ready,cost;};
int main(){
    Row a;
    std::array<unsigned,256> rf{};
    unsigned n=0,cond=0,err=0,charge=0,suspect=0,diff=0,issued=0,badcond=0,worst=0,writes=0;
    while(fread(&a,sizeof a,1,stdin)){
        n++;
        auto reg=[&](int i){return unsigned((a.fields>>(i*8))&255);};
        unsigned e=a.time,t=a.time>>32,issue=a.ready,seen=a.ready>>32;
        unsigned should=t+10,native=t+10;
        bool test=false;
        for(int j=0;j<3;j++){
            unsigned r=reg(j);
            assert(r<66||r==255);
            if(r==255||r==65)continue;
            should=std::max(should,rf[r]);
            if(reg(0)!=65)native=std::max(native,rf[r]);
            else test=true;
        }
        assert((native==seen||should==seen)&&seen<=issue&&issue<=e);
        suspect+=test;
        diff+=should!=seen;
        issued+=should>issue;
        if(should>issue)worst=std::max(worst,should-issue);
        if(reg(4)==3){
            cond++;err+=a.cost!=0;charge+=a.cost;badcond+=should>issue;
        }else assert(!a.cost);
        if(reg(3)<65)rf[reg(3)]=e;
        writes+=reg(3)==65;
    }
    assert(feof(stdin));
    printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",n,cond,err,charge,suspect,diff,issued,badcond,worst,writes);
}
