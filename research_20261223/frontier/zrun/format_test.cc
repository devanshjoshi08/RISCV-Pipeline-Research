#include "format.hh"
using namespace packed;
int main(){
 U64 n=0;
 for(U z:{0u,1u,span-1,span,span+3,codes-1})for(U m=3;m<=131072;m++)for(U g=0;g<=stop;g++){
  if(g!=stop&&g+m>15)continue;
  unsigned char a[10]={};U next=g==stop?~0u:g+m;
  encode(a,{0,m,z},next);
  U after=0;auto e=decode(a,0,after);
  assert(e.word==z&&e.m==m&&next==after);
  for(U i=packed::size(e);i<10;i++)assert(!a[i]);
  n++;
 }
 Rotate a;Reg r={100000,4,8};
 for(U j=1;j<=43690;j++){
  U z=a.consume(4,0);
  assert(packed::bind(z,r)==100000-j);
 }
 assert((a.result(r)==Reg{56310,56311,56312}));
 cout<<"cases,repeat_chain,final\n"<<n<<",43690,"<<a.result(r)[0]<<"\n";
}
