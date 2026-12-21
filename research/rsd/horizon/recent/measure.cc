// Program order is an optimistic scheduling approximation, including invalidation.
#include <cassert>
#include <cstdio>
#include <array>
#include <cstdint>
#include <deque>
#include <algorithm>
using U=uint32_t;
struct Ref {U pc,op,next,rd,v,flags;};
struct Data {U idx=0,addr=0,kind=0,pc=0,value=0;};
struct Load {
    Data d;
    unsigned hits=0,other=0;
};
struct Counts {U write=0,rejected=0,hits=0,covers=0,cross=0,cross_misses=0,rom=0,rom_misses=0;};
struct Pending {U start;Data d;unsigned mode;};
constexpr U base=0x80000000u;
static U version[131072];
static bool current(Data d){
    if(!d.idx)return false;
    if(d.addr<65536)return true;
    for(unsigned j=0;j<(1u<<(d.kind&3));j++)if(version[d.addr-base+j]>d.idx)return false;
    return true;
}
static U index(U addr,unsigned i){
    U mixed=addr^(addr>>7)^(addr>>14)^(addr>>21)^(addr>>28);
    return mixed&(i<3?31u:127u);
}
static bool match(Data ref,Data now){
    if(ref.addr!=now.addr||ref.kind!=now.kind||!current(ref))return false;
    assert(ref.idx<now.idx&&ref.value==now.value);
    return true;
}
static int sign(U i){return int(i&2047u)-int(i&2048u);}
int main(int argc,char** argv) {
    assert(argc==2);
    auto m=fopen(argv[1],"r");assert(m);
    U at=0,pc=0;int w=fscanf(m,"%u %u",&at,&pc);
    std::array<U,32> rf{},last{};
    std::array<Load,32> producer{};
    Data table[6][128]{};
    Counts totals[7]{};
    std::deque<Pending> queue;
    std::deque<Data> recent;
    U loads=0,cond=0,direct=0,early=0,errors=0,n=0,missed=0;
    Ref e;
    while(fread(&e,sizeof(e),1,stdin)){
        ++n;
        bool miss=w==2&&at+1==n;
        if(miss){
            assert(pc==e.pc&&(e.flags&1));
            w=fscanf(m,"%u %u",&at,&pc);
            errors++;
        }
        while(!queue.empty()&&queue.front().start+64<=n){
            auto p=queue.front();queue.pop_front();
            for(unsigned j:{p.mode,p.mode+3}){
                if(current(p.d)){table[j][index(p.d.addr,j)]=p.d;totals[j].write++;}
                else totals[j].rejected++;
            }
        }
        U op=e.op&127,a=e.op>>15&31,b=e.op>>20&31,k=e.op>>12&7;
        Load value{};
        if(op==35||op==3){
            U off=(op==3?e.op>>20:((e.op>>25)<<5)|(e.op>>7&31));
            U ad=rf[a]+sign(off),len=1u<<(k&3);
            assert(len<=4 && !(ad&(len-1)));
            if(op==35){
                assert(ad>=base&&ad-base<=131072-len);
                for(U z=0;z<len;z++)version[ad-base+z]=n;
            }else{
                assert((ad<65536&&ad+len<=65536)||(ad>=base&&ad-base<=131072-len));
                if(e.rd){
                    loads++;
                    value.d=Data{n,ad,k,e.pc,e.v};
                    auto observe=[&](Data old,unsigned j){
                        if(!match(old,value.d))return false;
                        value.hits|=1u<<j;
                        if(old.pc!=e.pc)value.other|=1u<<j;
                        return true;
                    };
                    for(unsigned j=0;j<6;j++)observe(table[j][index(ad,j)],j);
                    for(auto it=recent.rbegin();it!=recent.rend();++it)if(observe(*it,6))break;
                    queue.push_back({n,value.d,0});
                }
                recent.push_back(value.d);
                if(recent.size()>15)recent.pop_front();
            }
        }else if(op==99){
            cond++;
            U src=producer[b].d.idx>producer[a].d.idx?b:a;
            Load v=producer[src];
            if(v.d.idx&&n-v.d.idx<=32){
                direct++;
                queue.push_back({n,v.d,1});
                if(miss)queue.push_back({n,v.d,2});
                if(last[src==a?b:a]<v.d.idx){
                    early++;missed+=miss;
                    for(unsigned j=0;j<7;j++){
                        if(!(v.hits>>j&1))continue;
                        auto& s=totals[j];
                        s.hits++;s.covers+=miss;
                        if(v.other>>j&1){s.cross++;s.cross_misses+=miss;}
                        if(v.d.addr<65536){s.rom++;s.rom_misses+=miss;}
                    }
                }
            }
        }
        if(e.rd){last[e.rd]=n;rf[e.rd]=e.v;producer[e.rd]=value;}
    }
    assert(feof(stdin)&&w==EOF);
    unsigned tail[3]={};
    for(auto const& p:queue)tail[p.mode]++;
    for(unsigned j=0;j<7;j++){
        auto& s=totals[j];
        printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",j,n,loads,cond,errors,
            direct,early,missed,s.write,s.rejected,j==6?0:tail[j%3],s.hits,s.covers,s.cross,s.cross_misses,
            s.rom,s.rom_misses,s.covers-s.rom_misses);
    }
}
