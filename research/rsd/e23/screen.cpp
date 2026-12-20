#include "phase.hpp"
#include "../compact/tage.hpp"
#include "../baselines/models.hpp"
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
using U=uint32_t;
struct Event {U pc,i; uint8_t y;};
int main(int argc,char **argv){
  assert(argc>=3);
  std::cout<<"program,w,k,p,mode,delay,conditional,misses,gehl_miss,periodic,changed,changed_raw_errors,changed_errors\n";
  U warm=std::stoul(argv[1]);
  for(int a=2;a<argc;a++){
    std::string name=argv[a]; name=name.substr(name.rfind('/')+1); name.resize(name.size()-3);
    std::ifstream f(argv[a],std::ios::binary);
    Event b{};
    std::vector<Event> rows;
    while(f.read((char*)&b,9)){assert(!(b.pc&3)&&b.y<=1&&(rows.empty()||b.i>rows.back().i));rows.push_back(b);}
    assert(f.eof()&&f.gcount()==0&&rows.size());
    std::vector<U> keys(rows.size()),raw(rows.size());
    std::vector<bool> err(rows.size());
    for(U w:{10,30})for(U d:{0,16}){
      for(U m:{0,1,2,3})for(U k0:{2,3,4,5,6,7})for(U p:{1,2,3}){
        U k=w-10+k0;
        if((!m&&(k0!=2||p!=1))||p*2>k)continue;
        Phase q(w,k,p,m);CompactTage table; Gehl gehl;
        U h=0,index=0,head=0,wrong=0,n=0,gw=0,periodic=0,changed=0,was=0,now=0;
        for(auto [pc,i,t]:rows){
          keys[index]=h;
          while(head<index&&rows[head].i+d<i){
            table.train(rows[head].pc,keys[head],rows[head].y);
            if(w==10)gehl.train(rows[head].pc,keys[head],rows[head].y);
            head++;
          }
          if(i>warm){
            bool e=table.predict(pc,h)!=t;
            if(!m){raw[index]=h;err[index]=e;}
            wrong+=e;n++;
            if(w==10)gw+=gehl.predict(pc,h)!=t;
            periodic+=q.repeat(h);
            if(h!=raw[index]){changed++;was+=err[index];now+=e;}
          }
          h=q.next(h,t);index++;
        }
        std::cout<<name<<","<<w<<","<<k<<","<<p<<","<<m<<","<<d<<","<<n<<","<<wrong<<","<<(w==10?int(gw):-1)<<","<<periodic<<","<<changed<<","<<was<<","<<now<<"\n";
      }
    }
  }
}
