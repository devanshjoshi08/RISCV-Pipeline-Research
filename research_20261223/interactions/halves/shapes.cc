#include "../../frontier/trace.hh"
#include <algorithm>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
char kind(int r){return r<32?'x':r<64?'v':r==64?'f':'z';}
struct Stat{
    U seen=0,aligned=0,plus=0,diff=0,zero=0,both=0,small=0;
    U prev=0,sample=0,idx=0,lo=0,hi=0,pc=0;
    int first=0;
    void add(const Rec&r,Val*reg,int n){
        U base=r.nin?reg[r.in[0]].lo:0U;
        U second=r.nin>1?reg[r.in[1]].lo:0U;
        Val v{};for(int j=0;j<r.nin;j++)if(kind(r.in[j])=='v')v=reg[r.in[j]];
        for(int j=0;j<r.nout;j++)if(kind(r.out[j])=='v')v=r.v[j];
        if(!seen){sample=base;idx=second;lo=v.lo;hi=v.hi;pc=r.pc;first=n;}
        plus+=seen&&base==prev+64;diff+=seen&&base!=prev;prev=base;
        seen++;aligned+=(base%64==0);zero+=!second;both+=v.lo==v.hi;small+=second<=(1u<<30);
    }
};
int main(int argc,char**argv){
    Source in(argv[1]);Rec r;int n=0;
    map<pair<string,U>,Stat> stats;Val reg[Regs]{};
    while(in.read(r)){
        n++;
        if((r.kind==6||!r.nout)&&(r.kind==6||r.kind==0||r.kind==7)){
            string s=to_string(r.kind)+".";
            for(int i=0;i<r.nin;i++)s+=kind(r.in[i]);s+=".";
            for(int i=0;i<r.nout;i++)s+=kind(r.out[i]);
            if(!r.nout||s=="6.xx.v"||s=="6.x.v"||s=="6.xx.vv"||s=="6.x.vv"){
                stats[{s,0}].add(r,reg,n);stats[{s,r.pc}].add(r,reg,n);
            }
        }
        for(int i=0;i<r.nout;i++)if(r.out[i]!=65)reg[r.out[i]]=r.v[i];
    }
    assert(n==2400000);cout<<"name,shape,pc,n,align64,plus64,diff,index0,indexsmall,samehalves,example,first,base,index,lo,hi\n";
    for(auto&[k,s]:stats){
        if(k.second&&s.seen<10)continue;
        cout<<argv[2]<<","<<k.first<<","<<hex<<k.second<<dec<<","<<s.seen<<","<<s.aligned<<","<<s.plus<<","<<s.diff<<","<<s.zero<<","<<s.small<<","<<s.both<<","<<hex<<s.pc<<dec<<","<<s.first<<","<<hex<<s.sample<<","<<s.idx<<","<<s.lo<<","<<s.hi<<dec<<"\n";
    }
}
