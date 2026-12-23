#include "outparam.hh"
template<class T,int d>__attribute__((noinline))T* choose(T*const*slots,U x,U threshold){
   T* p=slots[select_slot<d>(x,threshold)];
   *p=T(x);
   return p;
}
template<class T,int init,int path>__attribute__((noinline))U operate(Callback<T> f,U n,U seed,U threshold,U initial,U mask){
   T result[2];
   T* const slots[2]={result,result+1};
   U total=0;
   for(U i=0;i<n;i++){
      if constexpr(init==1)result[0]=0;
      if constexpr(init==2)result[0]=T(initial);
      auto* wrote=f(slots,seed+i,threshold);
      auto index=path==0?0:mask&(path==1?U(result):U(wrote));
      total+=result[index];
   }
   return total;
}
#define IMPL(T,A,P) template U operate<T,A,P>(Callback<T>,U,U,U,U,U);
#define MIX(T,A) IMPL(T,A,0) IMPL(T,A,1) IMPL(T,A,2)
#define ALL(T) MIX(T,0) MIX(T,1) MIX(T,2) template T* choose<T,1>(T*const*,U,U); template T* choose<T,5>(T*const*,U,U);
ALL(U)
ALL(I)
