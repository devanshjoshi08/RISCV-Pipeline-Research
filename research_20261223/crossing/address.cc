#define CROSSING_ONLY
#include "run.cc"
#undef CROSSING_ONLY
struct Item{Fn*f;int delay,old,load,base,place;};
#include "declare.hh"
struct Call{int slot,h;};
int main(int argc,char**argv){
    assert(argc==2);mt19937 gen(atoi(argv[1]));int n=20000;
    vector<Call> tests;
    for(int k=0;k<int(size(ops));k++)for(int h:{0,63,64})tests.push_back({k,h});
    alignas(128) U mem[16]{};
    puts("rep,order,index,delay,old,load,base,place,hits,n,initial,aliases,final,ns");
    for(int rep=0;rep<9;rep++){
        shuffle(tests.begin(),tests.end(),gen);
        U init=100000+(gen()&0x3fffffff);
        Answer known[2][65]{};
        for(int delay:{1,5})for(int h:{0,63,64}){
            if(delay==5){known[1][h]=ref(init,h,0,n);continue;}
            auto&v=known[0][h];v.value=init;
            for(int j=0;j<n;j++){
                uint32_t state=++v.value;
                state=(state^(state>>16))*0x7feb352du;
                bool choice=((state^(state>>15))&65535)>=unsigned(h*1024);
                v.slots[0]=v.value;v.slots[choice]=v.value+inc;v.value=v.slots[0];v.aliases+=!choice;
            }
        }
        int order=0;
        for(auto [k,h]:tests){
            auto [f,delay,old,load,base,place]=ops[k];
            f(mem,mem,inc,init-4096,h*1024,0,4096,0);
            fill_n(mem,3,0);fence();auto t0=chrono::steady_clock::now();fence();
            U r=f(mem,mem,inc,init,h*1024,0,n,0);
            fence();auto t1=chrono::steady_clock::now();
            auto ns=chrono::duration_cast<chrono::nanoseconds>(t1-t0).count();
            auto&v=known[delay==5][h];
            assert(r==v.value&&equal(v.slots.begin(),v.slots.end(),mem));
            printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%lld\n",rep,order++,k,delay,old,load,base,place,h,n,init,v.aliases,r,ns);
        }
        fflush(stdout);
    }
}
