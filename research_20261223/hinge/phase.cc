#define HINGE_RECEIVE_ONLY
#include "sender.cc"
constexpr int gaps[]={0,16,32,64,96,128,160,192,256};
template<int d> __attribute__((noinline))
Trace shifted(U*p,U*ready,U*ack,U b){
    Clock::time_point t;
    U spins=0;
    for(U k=b+1;k<=b+warm+L;k++){
        if(k==b+warm+1)t=Clock::now();
        U seen;
        asm volatile(
          "1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b\n"
          ".rept %c6\n add %0,%0,#1\n.endr\n sub %0,%0,#%c6\n add %0,%0,#1\n"
          "str %0,[%4]\n stlr %0,[%5]\n"
          :"=&r"(seen),"+&r"(spins):"r"(ack),"r"(k-1),"r"(p),"r"(ready),"i"(d):"cc","memory");
    }
    spin<0>(ack,b+warm+L);
    return {spins,chrono::duration<double,nano>(Clock::now()-t).count()/L};
}
template<size_t...I> constexpr auto pp(index_sequence<I...>){return array{shifted<gaps[I]>...};}
constexpr auto pf=pp(make_index_sequence<size(gaps)>{});
int main(int argc,char**argv){
    int seed=argc>=2?atoi(argv[1]):712221,repeats=argc>=3?atoi(argv[2]):16;
    mt19937 r(seed);
    U*p=rows+16*(r()%36);
    U*ready=p+128,*ack=p+384;
    vector<Job>list;
    for(int i=0;i<repeats;i++){
        auto lo=list.size();
        for(int k=0;k<nw;k++)for(int m=0;m<(int)size(gaps);m++)list.push_back({i,k,m});
        shuffle(list.begin()+lo,list.end(),r);
    }
    vector<Rec>a(list.size());
    vector<Trace>z(list.size());
    thread peer([&]{
        for(size_t i=0;i<list.size();i++)a[i]=readfn[list[i].job](p,ready,ack,i*(warm+L));
    });
    for(size_t i=0;i<list.size();i++)z[i]=pf[list[i].pace](p,ready,ack,i*(warm+L));
    peer.join();
    puts("trial,pace,delay,sender,reader,ns");
    for(size_t i=0;i<list.size();i++){
        auto h=list[i];U s=warm+L;
        assert(a[i].value==(2*s*i+1+s)*s/2);
        printf("%d,%d,%d,%.6f,%.6f,%.6f\n",h.trial,gaps[h.pace],waits[h.job],z[i].spins/double(s),a[i].wait/double(s),z[i].ns);
    }
}

