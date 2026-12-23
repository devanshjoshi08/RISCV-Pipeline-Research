#pragma once
#include <array>
#include <cstdio>
#include <cassert>
namespace chronology {
using W=uint64_t;
using Event=std::array<W,5>;
struct Reader {
  unsigned mode=window_audit::env("COMPARE");
  FILE*f=fopen("wire",mode?"rb":"wb");
  W totals=0,first=0,changed=0,ready=0,issue=0,exec=0,fetch=0,recovery=0,branches=0;
  static W both(W x,W y){assert(x<=UINT32_MAX&&y<=UINT32_MAX);return (x<<32)|y;}
  void see(W pc,W ft,W r,W i,W x,W next,W omit,bool tail,bool cond,bool miss){
    Event e{pc,both(ft,r),both(i,x),both(next,omit),W(tail)*4+W(cond)*2+W(miss)};
    ++totals;
    if(!mode){auto n=fwrite(&e,sizeof(e),1,f);assert(n==1);return;}
    Event a;auto n=fread(&a,sizeof(a),1,f);assert(n==1);
    assert(a[0]==e[0]&&(a[4]>>1)==(e[4]>>1));
    if(a==e)return;
    ++changed;if(!first)first=totals;
    ready+=uint32_t(a[1])!=r;
    fetch+=(a[1]>>32)!=ft;
    issue+=(a[2]>>32)!=i;
    exec+=uint32_t(a[2])!=x;
    recovery+=a[3]!=e[3];
    branches+=a[4]!=e[4];
  }
  void finish(){
    if(mode){assert(fgetc(f)==EOF&&feof(f));}
    assert(fclose(f)==0);
    std::cout<<"COMPARE "<<totals<<" "<<first<<" "<<changed<<" "<<ready<<" "<<issue<<" "<<exec<<" "<<fetch<<" "<<recovery<<" "<<branches<<std::endl;
  }
};
inline Reader witness;
}
