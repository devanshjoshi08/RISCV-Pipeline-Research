#pragma once
#include <cstdint>
// int_1 f184 site-specific controls. Discovery on member 1 chunk 0.
// The caller invokes note() after the forecast; no labels at f184 are
// used here. Always pass the accepted path of the previous control flow.
namespace heapctrl {
using U=std::uint64_t;
struct Model{
    int roots[32]{},r=0,c=0,k=0,scan=0,visits=0;
    int carry[64]{};
    bool valid=false;
    void note(U pc,bool y,U n){
       (void)n;
       if((pc&~U(65535))!=0xfffff0d80000ULL)return;
       switch(unsigned(pc&65535)){
          case 0xf288:
           if(!scan){r=c=k=visits=0;valid=false;}
           ++scan;
           break;
          case 0xf2cc:
           if(scan<1||scan>32||r>=32){valid=false;break;}
           if(!r){roots[r++]=scan-1;break;}
           if(y){roots[r]=roots[0];roots[0]=scan-1;}
           else{
              for(int j=r;j>1;--j)roots[j]=roots[j-1];
              roots[1]=scan-1;
           }
           ++r;
           break;
          case 0xf280:
           if(y){valid=scan>0&&scan<=32&&r>0;scan=0;}
           break;
          case 0xf490:++k;break;
          case 0xf0a0:c+=!y;break;
          case 0xf184:if(visits<64)carry[visits]=0;visits++;break;
          case 0xf1d0:if(visits&&visits<=64)++carry[visits-1];break;
       }
    }
    bool safe()const{return valid&&c>=0&&c<31&&k>=0&&c+k+r<=64&&roots[0]==c+1;}
    // High-confidence location only. Excludes the newly extracted root.
    int key(int j)const{
       int slot=1+j-c-k;
       return safe()&&slot>0&&slot<r?roots[slot]:-1;
    }
    // Lower-confidence shape of prefix and final child. Newly inserted
    // nodes have unknown rank. Zero is a crude, testable fallback.
    int guess(int j)const{
       if(!safe()||j<0||j>=c+k+r)return -1;
       if(j<c)return j<c-1?j+2:0;
       if(j<c+k)return 0;
       if(j==c+k+r-1)return c?1:0;
       return key(j);
    }
    // Controls 0 requires every older real rank, 1 fills unknown ranks
    // with the template, 2 uses the template without any data.
    int suggest(int j,const int*actual,int control=0)const{
       int d=key(j);if(d<0||j<0||j>=64)return -1;
       U mask=0;
       for(int h=0;h<j;++h){
          int q=control==2||!actual?-1:actual[h];
          if(q<0&&control)q=guess(h);
          if(q<0||q>=32)return -1;
          mask+=U(1)<<q;
       }
       return !(mask>>d&1);
    }
};
inline Model model;
inline void note(U pc,bool taken,U n){model.note(pc,taken,n);}
inline int key(int j){return model.key(j);}
inline int suggest(int j,const int*actual,int control=0){return model.suggest(j,actual,control);}
}
