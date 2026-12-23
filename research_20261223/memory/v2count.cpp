#include "v2reader.h"
#include <iostream>
using namespace std;
int main(int argc,char**argv) {
    cout<<"trace,total,read,write,multiread,multiwrite,rmw,read_width_bad,write_width_bad,feature_bad,rep,mem_branch,cond,sp_read,sp_write\n";
    for(int i=1;i<argc;i++) {
       string arg=argv[i]; auto pos=arg.find('=');
       V2Reader r(arg.substr(pos+1));
       int l=0,s=0,lr=0,sr=0,rw=0,w1=0,w2=0,bad=0,rep=0,br=0,cond=0,sl=0,ss=0;
       u64 pc=~0ULL;
       int n=r.scan(2400000,[&](int,const V2 &a){
          l+=!!a.ld[0]; s+=!!a.sto[0];lr+=!!a.ld[1];sr+=!!a.sto[1];rw+=a.ld[0] && a.sto[0];
          w1+=(!!a.ld[0] != !!a.lsize[0]) || a.lsize[0]>64; w2+=(!!a.sto[0]!=!!a.ssize[0]) || a.ssize[0]>64;
          bad+=a.features!=3; rep+=a.pc==pc;pc=a.pc;br+=a.br && (a.ld[0]||a.sto[0]);
          cond+=a.br && a.branch_type==2;
          bool stack=find(begin(a.src),end(a.src),6)!=end(a.src);
          sl+=stack && a.ld[0];ss+=stack && a.sto[0];
       });
       cout<<arg.substr(0,pos)<<","<<n<<","<<l<<","<<s<<","<<lr<<","<<sr<<","<<rw<<","<<w1<<","<<w2<<","<<bad<<","<<rep<<","<<br<<","<<cond<<","<<sl<<","<<ss<<endl;
    }
}
