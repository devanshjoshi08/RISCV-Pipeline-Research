#include "rank_carry.hh"
#include <cstdio>
#include <cassert>
#include <fstream>
#include <string>
int main(int argc,char**argv){
 assert(argc==2);std::ifstream in(argv[1]);std::string s;std::getline(in,s);
 unsigned long long pc;int n,y,p;
 int total=0,eligible=0,errors=0,base=0,won=0,lost=0;
 while(std::getline(in,s)){
    assert(sscanf(s.c_str(),"%d,%llx,%d,%d",&n,&pc,&y,&p)==4);
    if(pc==0xfffff0d8f184ULL&&n>400000){
       total++;
       int q=heapctrl::carry_only(heapctrl::model.visits);
       if(q>=0){
          eligible++;errors+=q!=y;base+=p!=y;
          won+=q==y&&p!=y;lost+=q!=y&&p==y;
       }
    }
    heapctrl::note(pc,y,n);
 }
 printf("%d,%d,%d,%d,%d,%d,%d\n",total,eligible,base,errors,won,lost,won-lost);
}
