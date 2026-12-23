#include "ops.hh"
#define PARAMS const Table&t,V start,V stride,V n,V offset,Direct*a,List*b,Ret*c
template<int form,int path> static inline V run(PARAMS){
    V words[2];V* const slots[]={words,words+1};
    V sum=0;
    for(V i=0;i<n;i++){
        V key=(start+i*stride)&(K-1);
        if constexpr(form==2){sum+=c(t,key);continue;}
        words[0]=0;
        if constexpr(form==0)a(t,key,words,words+1);
        else b(t,key,slots,words+1);
        sum+=words[path==1?offset:0];
    }
    return sum;
}
#define FUNC(f,m,p) V f(PARAMS){return run<m,p>(t,start,stride,n,offset,a,b,c);}
FUNC(pair0,0,0) FUNC(pair1,0,1) FUNC(list0,1,0) FUNC(list1,1,1) FUNC(returned,2,0)
