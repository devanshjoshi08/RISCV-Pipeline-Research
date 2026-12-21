// Rotate just the last eight *input wires* to the longest table.
// Every shift is applied equally to raw and encoded. No table feedback is
// allowed to alter the retired reference stream.
#include "../theory/union.hpp"
#include "../../compact/tage.hpp"
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using U=uint32_t;
struct Event {U pc,pos;uint8_t y;};
static U wire(U h,U r){
    U hi=h>>22;
    return (h&0x3fffff)|((((hi<<r)|(hi>>(8-r)))&255)<<22);
}
int main(int argc,char **argv){
    assert(argc>2);
    const U warm=std::stoul(argv[1]);
    PhaseUnion p2(30,22,4),p12(30,22,4096),family(30,22,0x1ffe);
    std::cout<<"program,rotation,branches,raw,p2,p12,marker,union12\n";
    for(int a=2;a<argc;a++){
        std::string n(argv[a]);n=n.substr(n.rfind('/')+1);n.resize(n.size()-3);
        std::ifstream f(argv[a],std::ios::binary);
        Event e{};U last=0,count=0;
        U raw=0,x=0,y=0,z=0;
        CompactTage tables[8][5];
        U bad[8][5]={};
        while(f.read((char*)&e,9)){
            assert(e.y<=1 && (e.pc&3)==0 && e.pos>last);
            last=e.pos; bool measured=last>warm;
            U collapse=p12.full(y)?(p12.decode(y)|(y&(1u<<29))):y;
            U histories[]={raw,x,y,collapse,z};
            for(U r=0;r<8;r++)for(U i=0;i<5;i++){
                U mask=wire(histories[i],r);
                auto &t=tables[r][i];
                if(measured)bad[r][i]+=t.predict(e.pc,mask)!=e.y;
                t.train(e.pc,mask,e.y);
            }
            count+=measured;
            raw=(raw*2+e.y)&0x3fffffff;
            x=p2.next(x,e.y);y=p12.next(y,e.y);z=family.next(z,e.y);
        }
        assert(f.eof() && !f.gcount() && count>0);
        for(U r=0;r<8;r++){
            std::cout<<n<<","<<r<<","<<count;
            for(auto v:bad[r])std::cout<<","<<v;
            std::cout<<"\n";
        }
    }
}
