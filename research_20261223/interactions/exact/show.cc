#include "../../memory/cbp.h"
#include <iostream>
#include <iomanip>
using namespace std;
int main(int argc,char**argv){
    Reader r(argv[1],160u<<20);Inst a;int seen=0,shown=0;u64 target=strtoull(argv[2],0,16);u64 reg[66]={};
    while(r.next(a)){
        seen++;
        if(a.pc>=target-44&&a.pc<=target+48&&seen>400000&&shown<60){
            cout<<dec<<setw(7)<<seen<<hex<<" "<<a.pc<<":"<<int(a.type)<<" ";
            for(int j=0;j<a.nin;j++)cout<<dec<<int(a.src[j])<<"="<<hex<<reg[a.src[j]]<<" ";
            if(a.load()||a.store())cout<<"["<<a.ea<<" /"<<int(a.size)<<"] ";
            if(a.branch())cout<<"->"<<a.target;
            if(a.nout)cout<<"=> ";
            for(int j=0;j<a.nout;j++)cout<<dec<<int(a.dst[j])<<"="<<hex<<a.value[j]<<" ";
            cout<<"\n";shown++;
        }
        for(int j=0;j<a.nout;j++)if(a.dst[j]!=65)reg[a.dst[j]]=a.value[j];
    }
}
