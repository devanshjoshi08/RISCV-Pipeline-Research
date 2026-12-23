#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
#include "legacy.h"
int main(){
    auto& b=cbp2016_tage_sc_l;auto origin=b.active_hist;
    auto h=origin;
    cout<<"age,live,exposed,tag,oldest\n";
    for(int j=0;j<m[NHIST];j++){
        int ptr=--h.ptghist;h.ghist[ptr&(HISTBUFFERLENGTH-1)]=!j;
        int diff=0,live=0,tags=0;
        for(int i=1;i<=NHIST;i++){
            h.ch_i[i].update(h.ghist,ptr);
            for(int k:{0,1})h.ch_t[k][i].update(h.ghist,ptr);
            if(!NOSKIP[i])continue;
            int bank=i-!(i&1);
            bool active=j<m[bank];
            auto idx=b.gindex(8,bank,0,h.ch_i)^b.gindex(8,bank,0,origin.ch_i);
            auto tag=b.gtag(8,bank,h.ch_t[0],h.ch_t[1])^b.gtag(8,bank,origin.ch_t[0],origin.ch_t[1]);
            if(!(i&1))idx^=(tag&((1<<LOGG)-1));
            assert((idx||tag)==active);
            live+=active;diff+=bool(idx||tag);tags+=bool(tag);
        }
        cout<<j<<','<<live<<','<<diff<<','<<tags<<','<<m[NHIST]<<'\n';
    }
}
