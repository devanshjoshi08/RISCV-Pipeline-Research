// Use the original unmodified public TAGE implementation for the key differential.
#include <algorithm>
#include <cassert>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
#include "seznec_cbp2025.h"
static CBP2025 bp;
static_assert(LOGG==10&&TBITS==14&&ASSOC==2&&NHIST==28&&PSK==1);
using BankKey=array<unsigned,3>;
using Keys=array<BankKey,NHIST+1>;
constexpr unsigned ctl=0x1004;
Keys query(unsigned pc,const cbp_hist_t& h){
    bp.Tagepred(pc,h);
    Keys g{};
    for(int i=1;i<=NHIST;i++)g[i]={GGI[0][i],GGI[1][i],unsigned(GTAG[i])};
    return g;
}
void basis(){
    cbp_hist_t h=bp.active_hist;
    fill_n(ghist,HISTBUFFERLENGTH,0);
    auto common=query(0x8004,h);
    cout<<"age,live,exposed,dindex,dtag,union_weight\n";
    for(int j=0;j<=m[NHIST];j++){
        int ptr=--h.ptghist;ghist[ptr&(HISTBUFFERLENGTH-1)]=!j;
        for(int i=1;i<=NHIST;i++){
            h.ch_i[i].update(ghist,ptr);
            for(int k:{0,1})h.ch_t[k][i].update(ghist,ptr);
        }
        auto changed=query(0x8004,h);
        unsigned A=1u<<(j%23),B=1u<<(j%13),C=1u<<(j%14);
        unsigned idx=A&1023U,tag=B^(C<<1);tag^=tag>>14;tag^=tag>>12;tag&=16383;
        int live=0,exposed=0;
        for(int i=1;i<=NHIST;i++){
            bool active=(j<m[i]);live+=active;exposed+=common[i]!=changed[i];
            assert(h.ch_i[i].comp==(active?A:0));
            assert(h.ch_t[0][i].comp==(active?B:0)&&h.ch_t[1][i].comp==(active?C:0));
            assert((common[i][0]^changed[i][0])==(active?2*idx:0));
            assert((common[i][2]^changed[i][2])==(active?tag:0));
            assert((common[i][1]^changed[i][1])==(active?2*(idx^(tag&255)):0));
        }
        cout<<j<<','<<live<<','<<exposed<<','<<idx<<','<<tag<<','<<popcount(idx)+popcount(tag)<<'\n';
    }
}
struct Snap{Keys g;uint64_t path,global;};
vector<Snap> stream(unsigned target,bool skip){
    fill_n(ghist,HISTBUFFERLENGTH,0);
    auto saved=bp.active_hist;
    vector<Snap> r;
    bp.history_update(0,0,ctl,1,skip,skip?target:ctl+4);
    for(int j=0;j<=m[NHIST]/5;j++){
        unsigned pc=target+4*j;
        auto&h=bp.active_hist;
        r.push_back({query(pc,h),h.phist,uint64_t(h.GH)});
        bp.history_update(j+1,0,pc,1,false,pc+4);
    }
    bp.active_hist=saved;
    return r;
}
void pairs(){
    cout<<"branch_target,intervening,live,different,index,tag,dpath,dglobal\n";
    for(unsigned dst:{ctl+4,ctl+8,ctl+12,ctl+16,ctl+20,ctl+36,ctl+68,ctl+132,ctl+4096}){
        auto a=stream(dst,false),b=stream(dst,true);
        for(int j=0;j<int(a.size());j++){
            int n=0,d=0,i=0,t=0;
            for(int l=1;l<=NHIST;l++){
                auto x=a[j].g[l],y=b[j].g[l];
                n+=m[l]>5*j;d+=x!=y;i+=x[0]!=y[0];t+=x[2]!=y[2];
            }
            if(dst==ctl+8&&j==3)assert(n>0&&!d&&a[j].path==b[j].path);
            cout<<dst<<','<<j<<','<<n<<','<<d<<','<<i<<','<<t<<','<<(a[j].path^b[j].path)<<','<<(a[j].global^b[j].global)<<'\n';
        }
    }
}
int main(int argc,char**){
    assert(m[1]==15&&m[NHIST]==5000);
    if(argc==1)basis();else pairs();
}
