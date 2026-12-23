#include "../../frontier/trace.hh"
#include <iostream>
#include <iomanip>
using namespace std;
int main(int argc,char**argv){
    assert(argc==5);Source src(argv[1]);Rec r;U reg[Regs]={};int i=0;
    U first=strtoull(argv[2],nullptr,0),last=strtoull(argv[3],nullptr,0),ptr=strtoull(argv[4],nullptr,0);
    auto near=[&](U x){return !ptr||x+128>=ptr&&x<=ptr+128;};
    while(src.read(r)){
        i++;bool show=i>=first&&i<=last;
        bool interesting=near(r.ea);
        for(int j=0;j<r.nin;j++)interesting|=near(reg[r.in[j]]);
        for(int j=0;j<r.nout;j++)interesting|=near(r.v[j].lo);
        if(show&&interesting){
            cout<<dec<<i<<hex<<" "<<r.pc<<":"<<int(r.kind);
            if(r.kind==1||r.kind==2)cout<<" ["<<r.ea<<" /"<<dec<<int(r.size)<<"]";
            for(int j=0;j<r.nin;j++){int x=r.in[j];cout<<" "<<dec<<x<<"="<<hex<<reg[x];}
            if(r.nout)cout<<" =>";
            for(int j=0;j<r.nout;j++){cout<<" "<<dec<<int(r.out[j])<<"="<<hex<<r.v[j].lo;if(r.v[j].hi)cout<<":"<<r.v[j].hi;}
            cout<<"\n";
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65)reg[r.out[j]]=r.v[j].lo;
        if(i>=last)break;
    }
}
