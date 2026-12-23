// Independent reconstruction for the fp_1 compare chain. No opcodes are assumed present.
#include "../memory/cbp.h"
#include <map>
#include <set>
#include <iostream>
#include <array>
#include <bit>
#include <cmath>
using namespace std;
static unsigned flags(u64 a,u64 b){
    assert(a<(1ull<<31)&&b<(1ull<<31));
    return 8*(a<b)+4*(a==b)+2*(a>=b);
}
struct Cache{
    vector<array<u64,8>> lines;
    Cache(int kb):lines(kb*2){}
    bool access(u64 x){
        bool hit=false;u64 want=x;assert(x);
        for(auto&v:lines[x%lines.size()]){
            swap(v,x);
            if(want==x){hit=true;break;}
        }
        return hit;
    }
};
// Independent inclusive recency curves assembled only for the two focal streams.
struct Load{
    u64 a=0,value=0,pc=0,reuse=0;
    int level=0;
    bool stable=false;
};
int main(int argc,char**argv){
    assert(argc==3);Reader stream(argv[1],160u<<20);
    constexpr u64 pc=0xfffff0d55efcull;
    Inst r;u64 v[66]{};
    map<u64,int> hist[5];map<pair<u64,u64>,int> joint;
    map<u64,Load> prev;
    Cache c1(32),c2(512),c3(8192);
    array<u64,5> last{};
    array<Load,2> pair{};
    int n=0,seen=0,misses[4][4]{},train=0,test=0,eligible=0,same=0,truth[4]{};
    while(stream.next(r)){
        n++;assert(n<=2400000);
        shift_left(last.begin(),last.end(),1);last.back()=r.pc;
        if(r.load()||r.store()){
            int level=3;
            for(u64 line=r.ea>>6;line<=(r.ea+r.size-1)>>6;line++){
                if(c3.access(line))level=min(level,2);
                if(c2.access(line))level=min(level,1);
                if(c1.access(line))level=0;
            }
            if(r.pc==pc-16||r.pc==pc-12){
                int k=r.pc==pc-12;assert(r.scalar()&&r.size==4);
                auto&p=prev[r.ea];auto&a=pair[k];a={r.ea,r.value[0],r.pc,p.pc?u64(n)-p.reuse:0,level,bool(p.pc&&p.value==r.value[0])};
                p=a;p.reuse=n;
            }
        }
        if(r.pc==pc-8&&n>=5&&v[5]){
            ++seen;assert(r.nout==1&&r.dst[0]==64&&r.src[0]==5&&r.src[1]==7);
            assert(v[7]==pair[0].value&&r.value[0]==flags(v[5],v[7]));
        }
        if(r.pc==pc-4&&n>=5&&v[5]){
            assert(r.nout==1&&r.dst[0]==64&&r.src[0]==64&&r.src[1]==5&&r.src[2]==6);
            assert(v[6]==pair[1].value&&r.value[0]==(v[5]>v[7]?flags(v[5],v[6]):4));
        }
        if(r.pc==pc&&n>=5&&v[5]){
            for(int k=0;k<5;k++)assert(last[k]==pc-16+4*k);
            auto a=pair[0],b=pair[1];auto t=v[5];
            assert(r.type==3&&r.nin==1&&r.src[0]==64&&r.taken==(max(a.value,b.value)>=t));
            assert(r.taken==(!(v[64]&2)||(v[64]&4)));
            if(n<=400000)train++;
            else{
                int status=2*(a.value>=t)+(b.value>=t);truth[status]++;test++;
                misses[a.level][b.level]++;
                hist[0][t]++;hist[1][a.value]++;hist[2][b.value]++;
                hist[3][a.a-b.a]++;hist[4][a.a&63]++;joint[{a.value,b.value}]++;
                for(Load x:{a,b}){eligible+=x.reuse>0;same+=x.stable;}
                cout<<n<<','<<t<<','<<a.value<<','<<b.value<<','<<a.a<<','<<b.a<<','<<a.level<<','<<b.level<<','<<status<<','<<a.reuse<<','<<b.reuse<<'\n';
            }
        }
        for(int i=0;i<r.nout;i++)if(r.dst[i]!=65)v[r.dst[i]]=r.value[i];
    }
    cerr<<"total "<<n<<" first_cmp "<<seen<<" branch "<<train+test<<" last_pc "<<hex<<r.pc<<dec<<"\n";assert(n==2400000);
    cerr<<argv[2]<<' '<<train<<' '<<test<<" joint "<<joint.size()<<" repeated_same "<<same<<'/'<<eligible<<" unique_addresses "<<prev.size()<<'\n';
    for(auto&j:hist){
        vector<std::pair<int,u64>> arr;for(auto [k,x]:j)arr.emplace_back(x,k);
        sort(arr.rbegin(),arr.rend());cerr<<arr.size()<<" * ";for(int k=0;k<min(6,int(arr.size()));k++)cerr<<int64_t(arr[k].second)<<"="<<arr[k].first<<" ";cerr<<'\n';
    }
    cerr<<"branch matrix";for(auto t:truth)cerr<<" "<<t;cerr<<'\n';
    for(auto&a:misses){for(auto z:a)cerr<<z<<' ';cerr<<'\n';}
}
