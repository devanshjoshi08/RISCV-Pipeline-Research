#include "../theory/union.hpp"
#include "../theory/oneshot.hpp"
#include "../../compact/tage.hpp"
#include "../../e23/phase.hpp"
#include <cassert>
#include <fstream>
#include <string>
#include <iostream>
#include <vector>
using U=uint32_t;
struct Event {U pc,pos; uint8_t y;};
static U step(U mode,U h,bool y){
    static const PhaseUnion p2(30,22,4),p12(30,22,4096),multi(30,22,0x1ffe),small(30,22,0x3e);
    static const OneShot a(2),b(12);
    static const Phase q(30,22,2,1);
    switch(mode){
        case 30:return ((h<<1)|y)&0x3fffffff;
        case 31:assert(p2.next(h,y)==q.next(h,y));return p2.next(h,y);
        case 38:return p12.next(h,y);
        case 40:return small.next(h,y);
        case 41:return multi.next(h,y);
        case 42:return a.next(h,y);
        case 43:return b.next(h,y);
    }
    assert(false);return 0;
}
int main(int argc,char *argv[]){
    assert(argc>2);U warm=std::stoul(argv[1]);
    std::cout<<"program,mode,delay,conditional,misses,changed,corrected,regressed,persisted,changed_better\n";
    for(int i=2;i<argc;i++){
        std::string n(argv[i]);n=n.substr(n.rfind('/')+1);n.resize(n.size()-3);
        std::ifstream f(argv[i],std::ios::binary);
        Event e{};std::vector<Event> v;
        while(f.read((char*)&e,9)){assert(e.y<=1&&!(e.pc&3)&&(v.empty()||v.back().pos<e.pos));v.push_back(e);}
        assert(f.eof()&&!f.gcount()&&!v.empty());
        std::vector<bool> raw(v.size());
        std::vector<U> saved(v.size());
        for(U delay:{0,16})for(U m:{30,31,38,40,41,42,43}){
            CompactTage tage;
            U stored=0,truth=0,start=0,cond=0,bad=0,diff=0,correct=0,worse=0,carry=0;
            int direct=0;
            for(U j=0;j<v.size();j++){
                auto p=v[j];
                while(start<j&&v[start].pos+delay<p.pos){
                    tage.train(v[start].pc,saved[start],v[start].y);
                    start++;
                }
                bool miss=tage.predict(p.pc,stored)!=p.y;
                if(m==30)raw[j]=miss;
                if(p.pos>warm){
                    ++cond;bad+=miss;diff+=stored!=truth;
                    correct+=raw[j]&&!miss;worse+=!raw[j]&&miss;
                    if(stored==truth)carry+=raw[j]!=miss;
                    else direct+=int(raw[j])-int(miss);
                }
                saved[j]=stored;
                stored=step(m,stored,p.y);truth=step(30,truth,p.y);
            }
            std::cout<<n<<","<<m<<","<<delay<<","<<cond<<","<<bad<<","<<diff<<","<<correct<<","<<worse<<","<<carry<<","<<direct<<"\n";
        }
    }
}
