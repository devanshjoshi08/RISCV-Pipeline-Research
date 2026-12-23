#include "../cbp.h"
#include <iostream>
using namespace std;
int main(int argc,char**argv){
 if(argc<4)return 1;
 Reader r(argv[1]);Inst a;u64 reg[66]{};
 int start=atoi(argv[2]),stop=atoi(argv[3]);u64 key=0;
 for(int n=1;n<=stop;n++){
   require(r.next(a),"short");if(n==start)key=a.ea;
   bool touch=false;
   if(n>=start){
      for(int j=0;j<a.nin;j++){u64 v=reg[a.src[j]];touch|=v>=key&&v<key+8;}
      if(a.load()||a.store())touch|=a.ea>=key&&a.ea<key+8;
      if(touch){
        cout<<dec<<n<<" "<<hex<<a.pc<<dec<<" "<<int(a.type)<<" ";
        if(a.load()||a.store())cout<<hex<<a.ea<<"/"<<dec<<int(a.size)<<" ";
        for(int j=0;j<a.nin;j++){int id=a.src[j];cout<<dec<<id<<":"<<hex<<reg[id]<<" ";}
        cout<<"> ";
        for(int j=0;j<a.nout;j++)cout<<dec<<int(a.dst[j])<<":"<<hex<<a.value[j]<<" ";
        cout<<"\n";
      }
   }
   for(int j=0;j<a.nout;j++)if(a.dst[j]!=65)reg[a.dst[j]]=a.value[j];
 }
}
