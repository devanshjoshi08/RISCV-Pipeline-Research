#define main bounded_wait_driver
#include "m5_wait.cc"
#undef main
struct Row{int block,j,h,phase;U n,start,final;long long ns;};
int main(int argc,char**argv){
    std::mt19937 gen(argc>1?std::strtoul(argv[1],nullptr,0):0xc2575);
    std::vector<Case> panel;
    for(int j:{0,1,2,3,4,5,6,7,8,9,10,15})for(int h:{0,63,64})if(j<10||h==64)panel.push_back({j,h});
    alignas(128) U area[16]{};
    std::vector<Row> data;data.reserve(panel.size()*4*8);
    for(int block=0;block<4;block++){
        std::shuffle(panel.begin(),panel.end(),gen);
        for(auto [j,h]:panel){
            U initial=1000000+(gen()&0x3fffff);
            U threshold=h*1024,delta=U(1)<<32;
            auto f=probes[j];
            U result=initial;
            for(int phase=0;phase<8;phase++){
                U count=phase==0?1024:phase==1?8192:131072;
                U start=result;
                sync_data();auto t0=std::chrono::steady_clock::now();sync_data();
                result=f(area,area,delta,start,threshold,0,count,0);
                sync_data();auto t1=std::chrono::steady_clock::now();
                auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(t1-t0).count();
                assert(I(result)==I(start+count));
                if(!h)assert(result==start+count);
                if(h==64)assert(result==start+count*(1+delta));
                data.push_back({block,j,h,phase,count,start,result,ns});
            }
        }
    }
    puts("block,variant,hits,phase,n,start,final,ns");
    for(auto &r:data)printf("%d,%d,%d,%d,%llu,%llu,%llu,%lld\n",r.block,r.j,r.h,r.phase,r.n,r.start,r.final,r.ns);
}
