#include "../../frontier/cross/v2.hh"
#include <algorithm>
#include <array>
#include <bit>
#include <deque>
#include <iostream>
#include <unordered_map>
using namespace std;
using U=uint64_t;using B=uint8_t;
struct Bytes{
    array<B,64> val{};
    U mask=0; // Bytes whose latest current value is known.
};
struct Saved{
    Bytes data;
    int when=0,birth=0; U changed=0;
};
struct Epoch{
    U tag=~U(0);
    int last=0;
    U dirty=0,unknown=0,ever=0;
    Bytes initial;
};
struct State{
    deque<Saved> history;
    bool externallyWritten=false;
};
#define FIELDS(X) X(miss) X(rfo) X(evicted) X(dirty) X(silent) X(restored) X(unknown) X(transfers) X(bytes) X(sectors) X(repeat) X(two) X(four) X(eight) X(adjacent) X(within64) X(within512) X(within4096) X(repeatbyte) X(repeatsector) X(nearest) X(known) X(external)
struct Count{
#define FIELD(k) U k=0;
    FIELDS(FIELD)
#undef FIELD
    void show()const{
#define FIELD(k) cout<<","<<k;
    FIELDS(FIELD)
#undef FIELD
    }
};
static U sectors(U v){v|=v>>1;v|=v>>2;v|=v>>4;return v&0x0101010101010101ULL;}
static U difference(const Bytes&a,const Bytes&b){
    U mask=0,known=a.mask&b.mask;
    while(known){
        U x=countr_zero(known);known&=known-1;
        if(a.val[x]!=b.val[x])mask|=1ULL<<x;
    }
    return mask;
}
struct Table{
    vector<array<Epoch,8>> ways;
    unordered_map<U,State> records;
    Count stats;int serial=0;
    Table(int kb):ways(kb*2){}
    void end(const Epoch&w,const Bytes&now,bool valid,int n){
        if(valid)stats.evicted++;
        if(!w.dirty)return;
        auto&hist=records[w.tag];auto&d=hist.history;
        U net=difference(w.initial,now)&w.dirty;
        if(valid){
            stats.dirty++;stats.silent+=!w.unknown&&!w.ever;stats.restored+=!w.unknown&&w.ever&&!net;
            stats.unknown+=!!w.unknown;
        }
        if(hist.externallyWritten){
            d.clear();hist.externallyWritten=false;if(valid)stats.external++;
        }
        if(!net&&!w.unknown)return;
        serial++;
        if(valid){
            stats.transfers++;stats.bytes+=popcount(net|w.unknown);stats.sectors+=popcount(sectors(net|w.unknown));
            stats.known+=!d.empty();
        }
        // A change to an initially unseen byte breaks all earlier identities.
        if(w.unknown)d.clear();
        int depth=1;U touched=net;
        if(valid)for(auto&past:d){
            ++depth;touched|=past.changed;
            if(!(touched&~past.data.mask)&&!difference(past.data,now)){
                stats.repeat++;stats.two+=depth<=2;stats.four+=depth<=4;stats.eight+=depth<=8;
                int gap=serial-past.when;
                stats.adjacent+=gap<=16;stats.within64+=gap<=64;stats.within512+=gap<=512;
                stats.within4096+=gap<=4096;
                stats.repeatbyte+=popcount(net|w.unknown);stats.repeatsector+=popcount(sectors(net|w.unknown));
                stats.nearest+=n-past.birth;
                break;
            }
        }
        // Save the pre-eviction value. All overwritten bytes must be known for it to
        // be a verifiable candidate in a later generation. Unknown bytes are left
        // unchanged until a future first write, which clears history above.
        if(!w.unknown)d.push_front({w.initial,serial,n,net});
        while(d.size()>7)d.pop_back();
    }
    void access(U tag,U mask,const B*data,int off,int width,int t,bool store,bool score,bool mismatch,unordered_map<U,Bytes>&memory){
        auto&set=ways[tag%ways.size()];
        Epoch* selected=&set[0];auto&old=memory.at(tag);
        for(auto&w:set){
            if(w.tag==tag){selected=&w;break;}
            if(w.last<selected->last)selected=&w;
        }
        auto&w=*selected;
        if(w.tag!=tag){
            if(score){stats.miss++;stats.rfo+=store;}
            if(w.last)end(w,memory.at(w.tag),score,t);
            w={.tag=tag,.initial=old};
        }
        w.last=t;
        if(mismatch)records[tag].externallyWritten=true;
        if(store){w.unknown|=mask&~old.mask;w.dirty|=mask;}
        for(int k=0;k<width;k++){
            int p=off+k;U bit=1ULL<<p;
            if((old.mask&bit)&&store&&old.val[p]!=data[k])w.ever|=bit;
            if(!store&&!(old.mask&bit)){w.initial.mask|=bit;w.initial.val[p]=data[k];}
        }
    }
};
int main(int argc,char**argv){
    int n=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    vector<Table> cc;
    for(int k:{16,32,64,256,1024})cc.emplace_back(k);
    unordered_map<U,Bytes> memory;
    v2::Stream stream(argv[1]);int t=0,bad=0;
    for(int i=0;i<n;i++){
        auto&r=stream.next();
        for(int q=0;q<6;q++)if(r.size(q)&&r.address(q)){
            U a=r.address(q);int len=r.size(q);assert(len<=64);bool store=q>=4;
            for(int j=0;j<len;){
                U tag=(a+j)>>6;int off=(a+j)&63,width=min(len-j,64-off);
                U mask=(~U(0)>>(64-width))<<off;
                auto&m=memory[tag];bool conflict=false;
                const B*data=r.bytes+128+64*q+j;
                if(!store)for(int k=0;k<width;k++)if((m.mask>>(off+k)&1)&&m.val[off+k]!=data[k]){bad++;conflict=true;}
                ++t;for(auto&c:cc)c.access(tag,mask,data,off,width,t,store,i>=warm,conflict,memory);
                m.mask|=mask;
                for(int k=0;k<width;k++)m.val[off+k]=data[k];
                j+=width;
            }
        }
    }
    cout<<"name,n,kb,badread";
#define FIELD(k) cout<<"," #k;
    FIELDS(FIELD)
#undef FIELD
    cout<<"\n";
    for(auto&c:cc){cout<<argv[2]<<","<<n-warm<<","<<c.ways.size()/2<<","<<bad;c.stats.show();cout<<"\n";}
}
