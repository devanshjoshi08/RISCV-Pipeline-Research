#include "../e23/phase.hpp"
#include "../compact/tage.hpp"
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
using U=uint32_t;
struct Event{U pc,i;uint8_t y;};
int main(int argc,char **argv){
    assert(argc>1);std::cout<<"program,mode,delay,n,misses,changed,full\n";
    for(int a=1;a<argc;a++){
        std::string name=argv[a];name=name.substr(name.rfind('/')+1);name.resize(name.size()-3);
        std::ifstream f(argv[a],std::ios::binary);Event ev{};
        std::vector<Event> rows;
        while(f.read((char*)&ev,9)){
            assert((rows.empty()||ev.i>rows.back().i)&&!(ev.pc&3)&&ev.y<2);rows.push_back(ev);
        }
        assert(f.eof()&&f.gcount()==0&&!rows.empty());
        for(U mode:{0,1,3})for(U d:{0,16}){
            Phase q(30,22,2,mode);
            CompactTage predictor;
            std::vector<U> saved(rows.size());
            U i=0,h=0,at=0,raw=0,n=0,bad=0,changed=0,full=0;
            for(auto e:rows){
                saved[i]=h;
                while(at<i&&rows[at].i+d<e.i){
                    auto j=rows[at];predictor.train(j.pc,saved[at],j.y);at++;
                }
                bool pred=predictor.predict(e.pc,h);
                if(e.i>500000){
                    n++;bad+=pred!=e.y;changed+=raw!=h;full+=q.full(h);
                }
                h=q.next(h,e.y);
                raw=(raw*2+e.y)&q.mask;
                if(mode)assert(q.decode(h)==(raw&q.low));
                i++;
            }
            std::cout<<name<<","<<mode<<","<<d<<","<<n<<","<<bad<<","<<changed<<","<<full<<"\n";
        }
    }
}
