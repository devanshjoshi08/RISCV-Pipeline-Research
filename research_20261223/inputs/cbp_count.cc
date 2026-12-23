// Counts raw architectural instructions only. Trace fields per CBP25 lib/trace_reader.h at 60749662.
#include <cstdint>
#include <iostream>
#include <cstdio>
#include <string>
#include <stdexcept>
#include <vector>
int main(int argc,char** argv){
    if(argc!=2)return 2;
    int unit=std::stoi(argv[1]);
    std::ios::sync_with_stdio(false);
    std::vector<uint8_t> raw;
    const size_t block=1<<20;
    for(;;){
        size_t start=raw.size();raw.resize(start+block);
        size_t got=std::fread(raw.data()+start,1,block,stdin);raw.resize(start+got);
        if(got<block){if(std::ferror(stdin))return 1;break;}
    }
    auto b=raw.data();
    size_t p=0;unsigned long cnt=0,cond=0,loads=0,stores=0;
    try{
        auto take=[&](){if(p>=raw.size())throw std::out_of_range("end");return unsigned(b[p++]);};
        while(p<raw.size()){
            p+=8;auto op=take();
            if(op==8||op>=12)throw std::runtime_error("invalid opcode");
            if(op==1||op==2){p+=10+(op==2);loads+=op==1;stores+=op==2;}
            if((op>=3&&op<=5)||op>=9){
                auto taken=take();
                if(taken>1||(!taken&&op!=3))throw std::runtime_error("invalid taken");
                if(taken)p+=8;cond+=op==3;
            }
            auto src=take();
            for(unsigned j=0;j<src;++j)if(take()>65)throw std::runtime_error("invalid src");
            auto dest=take();size_t payload=0;
            for(unsigned j=0;j<dest;++j){auto r=take();if(r>65)throw std::runtime_error("invalid dst");payload+=r>=32&&r<64?16:8;}
            p+=payload;
            if(p>raw.size())break;
            if(++cnt%unit==0){
                std::cout<<cnt<<" "<<p<<" "<<cond<<" "<<loads<<" "<<stores<<"\n";
                cond=loads=stores=0;
            }
        }
    }catch(const std::out_of_range&){}
}
