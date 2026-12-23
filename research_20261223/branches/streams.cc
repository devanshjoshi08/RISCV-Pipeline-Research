#include "macro.h"
int main(int argc,char **argv){
 assert(argc>=5);
 int w=atoi(argv[2]),n=atoi(argv[3]);
 set<u64> inspect;
 for(int j=4;j<argc;j++)inspect.insert(strtoull(argv[j],nullptr,16));
 Input in(argv[1],w,n);
 deque<Macro> history;
 int nbranch=0;
 map<u64,int> hits;
 for(int i=0;i<n;i++){
   auto a=in.next();
   if(inspect.count(a.pc)){
      printf("%llx %d %d %d",(unsigned long long)a.pc,i,nbranch,a.taken);
      if(hits[a.pc]++<=1)for(auto &b:history)printf(" %llx:%d:%llx", (unsigned long long)b.pc,b.type,(unsigned long long)b.addr);
      puts("");
   }
   nbranch+=a.type==COND;
   history.push_back(a);if(history.size()>20)history.pop_front();
 }
}
