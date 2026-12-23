#include "../cbp.h"
#include <iostream>
#include <deque>
using namespace std;
int main(int argc,char**argv) {
  if(argc<2)return 1;
  string s=argv[1];Reader r(s.substr(s.find('=')+1));
  const u64 pc=0xfffff0d8f180;
  Inst a;
  u64 reg[66]{};
  int writer[66]{};
  int n=0,lo=argc>2?atoi(argv[2]):200000,last=0;
  deque<int> hits;
  while(r.next(a)&&n<1200000){
    n++;
    if(a.pc==pc&&n>lo&&!last)last=n;
    if(n>=lo&&((!last&&n-lo<110)||(last&&n-last<120))){
      cout<<dec<<n<<" "<<hex<<a.pc<<" "<<dec<<int(a.type)<<" ";
      if(a.load()||a.store())cout<<hex<<a.ea<<"/"<<dec<<int(a.size)<<" ";
      for(int j=0;j<a.nin;j++){int b=a.src[j];cout<<dec<<b<<":"<<hex<<reg[b]<<"@"<<dec<<writer[b]<<" ";}
      cout<<"> ";
      for(int j=0;j<a.nout;j++){int b=a.dst[j];cout<<dec<<b<<":"<<hex<<a.value[j]<<" ";}
      cout<<'\n';
    }
    for(int j=0;j<a.nout;j++){int b=a.dst[j];reg[b]=a.value[j];writer[b]=n;}
    if(last&&n-last>=120)break;
  }
}
