#pragma once
#include "../rankprog.h"
inline void ingest(QSample&q,const string&path,int n){
  int role=getenv("RAW_ROLE")?atoi(getenv("RAW_ROLE")):0;
  if(path.ends_with(".gz")||!role){ q.ingest(path,n);return;}
  V2Reader reader(path);
  int got=reader.scan(n,[&](int i,const V2&a){
    require(!a.ld[1]&&!a.sto[1]&&a.features==3&&a.lsize[0]<=64&&a.ssize[0]<=64,"unsupported v2");
    int addr=4;
    if(a.sto[0]&&!a.ld[0]&&!a.br){
      int count=0,last=0;
      for(int j=0;j<4;j++)if(a.src[j]&&a.src[j]!=26){count++;last=j;}
      if(count>=2)addr=last;
      if(role==2)addr=0;
    }
    q.step(i,a.pc,a.ld[0],a.lsize[0],a.sto[0],a.ssize[0],4,a.src,2,a.dst,addr,-1,a.br&&a.branch_type==2,a.taken,false,a.type!=0,a.ld[0],a.sto[0]);
  });
  require(got==n,"short v2");
  sort(q.ops.begin(),q.ops.end(),[](const Op&a,const Op&b){
    if(a.addr!=b.addr)return a.addr<b.addr;
    if(a.write!=b.write)return a.write>b.write;
    return a.n<b.n;
  });
}
