#pragma once
// Optimistic exact signatures. Causal diagnostic, no proposal to store full
// snapshots of all bank index/tag pairs per recent branch.
namespace enforce{
constexpr int N=36;
struct Snapshot{
 int n=-1;
 u32 x[N+1];
};
struct Site{
 Snapshot t[2][4];
};
inline unordered_map<u64,Site> recent;
inline u64 mask=0;
inline int mode=0,ordinal=0,tries=0,banned=0,selected=0,prior=0,affected=0;
inline bool measured=false;
inline void observe(u64 pc,bool dir,const int*index,const unsigned*tag,const bool*active){
 ++ordinal;
 measured=erng::stamp>=erng::start;
 mask=0;
 if(!mode)return;
 auto&owner=recent[pc];
 auto&a=owner.t[dir];auto&other=owner.t[!dir];
 for(int j=3;j>0;j--)a[j]=a[j-1];
 a[0].n=ordinal;
 for(int i=1;i<=N;i++)if(active[i]){
    assert(index[i]>=0&&index[i]<65536&&tag[i]<65536);
    a[0].x[i]=(u32(index[i])<<16)|tag[i];
 }
 for(int k=0;k<4;k++){
   auto&p=other[k];if(p.n<0||(mode==1&&ordinal-p.n>32))break;
   for(int i=1;i<=N;i++)if(active[i]&&p.x[i]==a[0].x[i])mask|=u64(1)<<i;
 }
}
inline void enter(){if(measured){tries++;affected+=mask!=0;}}
inline bool allow(int i){
 bool avoid=(mask>>i)&1;
 if(measured)banned+=avoid;
 return !avoid;
}
inline void placed(int i){
 if(measured){selected++;prior+=i;}
}
}
