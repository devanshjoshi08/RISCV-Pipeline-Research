#include "capacity.hpp"
#include "../compact/loop.hpp"
#include "../e23/phase.hpp"
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using U=uint32_t;
struct Event{U pc,pos; uint8_t y;};
struct Sample {U pc,pos,h; bool y; int loop;};
static U next(U mode,U h,bool y) {
    static const Phase saturating(30,22,2,1),collapse(30,22,2,3);
    if(mode==31)return saturating.next(h,y);
    if(mode==32)return collapse.next(h,y);
    U raw=(h*2+y)&0x3fffffff;
    if(mode==30)return raw;
    if(mode==35)return (raw&0x3fffff) | ((y==(h&1)?std::min(255u,(h>>22)+1):0u)<<22);
    assert(mode==37);
    U len=(h>>1)&255;
    if(y==(h&1))return len==255?h:h+2;
    return (((h>>9)&16383)<<16) | (std::min(127u,len)<<9) | y;
}
template<unsigned K> void test(const std::string& name,const std::vector<Sample>& list,U warm,U delay,U mode){
    CompactTage<K,false> pure;
    CompactTage<K,true> reduced;
    U at=0,n=0,miss=0,adj=0;
    for(auto &e:list){
        while(at<list.size() && list[at].pos+delay<e.pos){
            auto &p=list[at++];
            pure.train(p.pc,p.h,p.y);
            reduced.train(p.pc,p.h,p.y);
        }
        if(e.pos<=warm)continue;
        n++;miss+=pure.predict(e.pc,e.h)!=e.y;
        adj+=(e.loop>=0?e.loop:reduced.predict(e.pc,e.h))!=e.y;
    }
    std::cout<<name<<","<<((63<<K)+64)<<","<<delay<<","<<mode<<","<<n<<","<<miss<<","<<adj<<"\n";
}
int main(int argc,char **argv){
    assert(argc>2);
    std::cout<<"program,bits,delay,mode,count,tage,loop\n";
    U warm=std::stoul(argv[1]);
    for(int i=2;i<argc;i++){
        std::string name=argv[i]; name=name.substr(name.rfind('/')+1);name.resize(name.size()-3);
        std::ifstream f(argv[i],std::ios::binary);
        std::vector<Sample> list; Event e{};
        LoopControl l;
        while(f.read((char*)&e,9)){
            assert(!(e.pc&3)&&e.y<=1&&(list.empty()||list.back().pos<e.pos));
            list.push_back({e.pc,e.pos,0,bool(e.y),l.predict(e.pc)});
            l.train(e.pc,e.y);
        }
        assert(f.eof()&&f.gcount()==0&&!list.empty());
        for(U m:{30,31,32,35,37}){
            U h=0;for(auto &p:list){p.h=h;h=next(m,h,p.y);}
            for(U d:{0,16}){
                test<6>(name,list,warm,d,m);
                test<7>(name,list,warm,d,m);
                test<8>(name,list,warm,d,m);
            }
        }
    }
}
