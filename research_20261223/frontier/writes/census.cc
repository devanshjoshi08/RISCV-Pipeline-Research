#include "../cross/v2.hh"
#include <bit>
#include <algorithm>
#include <iostream>
#include <unordered_map>
using namespace std;
using U=uint64_t;
using B=unsigned char;
struct Memory{U seen=0;B data[64]{};};
struct Line{
    U tag=~U(0);int age=0;
    U dirty=0,unknown=0,ever=0,net=0,need=0,reads=0;
    bool first_store=false;
    B before[64]{};
};
static int sectors(U mask){
    mask|=mask>>4;mask|=mask>>2;mask|=mask>>1;
    return popcount(mask&0x0101010101010101ULL);
}
struct Count{
#define FIELDS(X) X(misses) X(rfo) X(evicted) X(hadstore) X(sole) X(full) X(partial) X(readafter) X(dirty) X(known) X(silent) X(restored) X(maybeSilent) X(maybeRest) X(bytes) X(ones) X(ever) X(final) X(sectors) X(nonSilent) X(netSec) X(lowerSec) X(netbytes) X(lower) X(oneword) X(unseen) X(fullwr) X(rmw) X(needold) X(sparse)
#define DECL(x) long x=0;
    FIELDS(DECL)
#undef DECL
    void print()const{
#define ACC(x) cout<<','<<x;
        FIELDS(ACC)
#undef ACC
    }
    void close(const Line&l){
        ++evicted;
        if(l.first_store){
            hadstore++;sole+=!l.need;full+=!l.need&&l.dirty==~U(0);partial+=!l.need&&l.dirty!=~U(0);
            readafter+=!l.need&&l.reads;needold+=popcount(l.need);
        }
        if(!l.dirty)return;
        ++dirty;
        known+=!l.unknown;
        silent+=!(l.unknown|l.ever);
        restored+=!l.unknown&&l.ever&&!l.net;
        maybeSilent+=!l.ever;maybeRest+=!l.net;
        bytes+=popcount(l.dirty);ones+=popcount(l.unknown);ever+=popcount(l.ever|l.unknown);
        final+=popcount(l.net|l.unknown);
        sectors+=::sectors(l.dirty);nonSilent+=::sectors(l.ever|l.unknown);
        netSec+=::sectors(l.net|l.unknown);lowerSec+=::sectors(l.net);
        netbytes+=popcount(l.net|l.unknown);lower+=popcount(l.net);
        oneword+=::sectors(l.dirty)==1;unseen+=l.unknown!=0;fullwr+=l.dirty==~U(0);rmw+=(l.need&l.dirty)!=0;
        sparse+=popcount(l.net|l.unknown)<=8;
    }
};
struct Cache{
    vector<array<Line,8>>sets;Count s;
    explicit Cache(int kb):sets(kb*2){}
    void at(U key,int off,int n,const B*value,const Memory&m,bool store,int t,bool score){
        auto&set=sets[key%sets.size()];auto*ptr=&set[0];
        for(auto&l:set){
            if(l.tag==key){ptr=&l;break;}
            if(l.age<ptr->age)ptr=&l;
        }
        if(ptr->tag!=key){
            if(score){++s.misses;s.rfo+=store;if(ptr->age)s.close(*ptr);}
            *ptr=Line{};ptr->tag=key;ptr->first_store=store;
        }
        ptr->age=t;
        U mask=(~U(0)>>(64-n))<<off;
        if(!store){ptr->need|=mask&~ptr->dirty;ptr->reads|=mask;return;}
        for(int j=0;j<n;++j){
            int b=off+j;U bit=1ULL<<b;
            if(!(ptr->dirty&bit)){
                if(m.seen&bit)ptr->before[b]=m.data[b];
                else ptr->unknown|=bit;
            }
            if((m.seen&bit)&&m.data[b]!=value[j])ptr->ever|=bit;
            if(!(ptr->unknown&bit)){
                if(ptr->before[b]!=value[j])ptr->net|=bit;
                else ptr->net&=~bit;
            }
        }
        ptr->dirty|=mask;
    }
};
int main(int argc,char**argv){
    if(argc==1){
        cout<<"name,n,kb,loads,writes,wbytes,compare,changed,unseenbyte,allknown,same,readcomp,badread";
#define NAME(x) cout<<"," #x;
        FIELDS(NAME)
#undef NAME
        cout<<'\n';return 0;
    }
    assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);v2::Stream stream(argv[1]);
    vector<Cache>cc;for(int kb:{16,32,64,256,1024})cc.emplace_back(kb);
    unordered_map<U,Memory>memory;
    int reads=0,writes=0,wbytes=0,unknown=0,checked=0,changed=0,allknown=0,same=0,rc=0,bad=0,t=0;
    for(int i=0;i<n;++i){
        auto&r=stream.next();
        for(int q=0;q<6;++q){
            int len=r.size(q);U a=r.address(q);if(!a||!len)continue;
            assert(len<=64);bool store=q>=4,score=i>=warm;
            const B*value=r.bytes+128+q*64;
            if(score){reads+=!store;writes+=store;wbytes+=store?len:0;}
            bool known=true,equal=true;
            for(int p=0;p<len;){
                U key=(a+p)>>6;int off=(a+p)&63,part=min(64-off,len-p);
                auto&m=memory[key];++t;
                for(auto&c:cc)c.at(key,off,part,value+p,m,store,t,score);
                for(int j=0;j<part;++j){
                    int b=off+j;U bit=1ULL<<b;
                    if(m.seen&bit){
                        bool test=m.data[b]==value[p+j];
                        if(store){
                            if(score){checked++;changed+=!test;}
                            equal&=test;
                        }else{++rc;bad+=!test;}
                    }else if(store){unknown+=score;known=false;}
                    m.data[b]=value[p+j];m.seen|=bit;
                }
                p+=part;
            }
            if(store&&score){allknown+=known;same+=known&&equal;}
        }
    }
    assert(wbytes==checked+unknown);
    for(auto&c:cc){
        cout<<argv[2]<<','<<n-warm<<','<<c.sets.size()/2<<','<<reads<<','<<writes<<','<<wbytes<<','<<checked<<','<<changed<<','<<unknown<<','<<allknown<<','<<same<<','<<rc<<','<<bad;
        c.s.print();cout<<'\n';
    }
}
