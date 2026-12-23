#include "../cross/v2.hh"
#include <algorithm>
#include <iostream>
#include <unordered_map>
using namespace std;
using U=uint64_t;
using B=unsigned char;
struct Delta{U old=0,pc=0;int t=0,reads=0,stores=0,d=0,load=0;bool stable=false;};
struct Status{int delta=0,run=0;};
struct Word{
    U data=0;unsigned seen=0,layout=0;
    int reads=0,id=0;
    array<int,8>last{};
    Delta previous;
    vector<Delta>stack;
    bool paired=false;
};
struct Counters{
#define METRICS(F) F(loads) F(stores) F(test) F(known) F(same) F(unit) F(inc) F(dec) F(unit64) F(stable) F(rmw) F(read16) F(adjusted) F(zero) F(adjacent) F(no_rd) F(adj_one) F(adj32) F(adj128) F(adj512) F(pair) F(ref) F(pair32) F(pair128) F(pair512) F(pair2048) F(st32) F(st64) F(both) F(sameins) F(noother) F(trained) F(onebit) F(overlap)
#define DECL(x) int x=0;
    METRICS(DECL)
#undef DECL
    void print()const{
#define VAL(x) cout<<','<<x;
        METRICS(VAL)
#undef VAL
    }
};
int main(int argc,char**argv){
    if(argc==1){
        cout<<"name,n,pc";
#define NAME(x) cout<<"," #x;
        METRICS(NAME)
#undef NAME
        cout<<'\n';return 0;
    }
    assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);v2::Stream f(argv[1]);
    unordered_map<U,Word>words;
    unordered_map<U,Status>per;
    unordered_map<U,Counters>pcs;
    Counters total;int stores=0;
    for(int i=1;i<=n;++i){
        auto&r=f.next();U pc=r.pc();bool roi=i>warm;
        for(int z=0;z<6;++z){
            int size=r.size(z);U addr=r.address(z);
            if(!size||!addr)continue;
            bool store=z>=4;
            stores+=store;
            if(roi){total.stores+=store;total.loads+=!store;if(store)pcs[pc].stores++;}
            bool exact=store&&(size==1||size==2||size==4||size==8)&&addr%size==0;
            for(int p=0;p<size;){
                U a=addr+p;int b=a&7,len=min(size-p,8-b);
                unsigned layout=((1u<<len)-1)<<b;
                U mask=~U(0)>>(64-8*len),val=0;memcpy(&val,r.bytes+128+64*z+p,len);
                auto&w=words[a>>3];U old=(w.data>>(b*8))&mask;
                bool known=(w.seen&layout)==layout;
                if(!store){
                    assert(!known||val==old);
                    w.reads++;for(int j=b;j<b+len;++j)w.last[j]=i;
                }else if(!exact){
                    w.stack.clear();w.previous={};w.layout=0;w.id=i;
                }else{
                    if(w.layout!=layout){w.stack.clear();w.previous={};w.paired=false;}
                    int age=INT32_MAX;
                    for(int j=b;j<b+len;++j)age=min(age,w.last[j]);
                    int loaded=age&&age>w.id?age:0;
                    bool single=known&&old!=val&&popcount(old^val)==1;
                    int d=!known||old==val?0:old+1==val?1:val+1==old?-1:0;
                    auto&hist=per[pc];bool stable=d&&hist.delta==d&&hist.run>=16;
                    hist.run=hist.delta==d?min(255,hist.run+1):1;hist.delta=d;
                    if(roi)for(auto*t:{&total,&pcs[pc]}){
                        ++t->test;t->known+=known;t->same+=known&&old==val;
                        t->unit+=bool(d);t->inc+=d>0;t->dec+=d<0;t->unit64+=d&&len==8;
                        t->stable+=stable;t->rmw+=d&&loaded==i;t->read16+=d&&loaded&&i-loaded<=16;
                        t->adjusted+=d&&old&&val;t->zero+=d&&(!old||!val);t->onebit+=single;
                    }
                    Delta now{old,pc,i,w.reads,stores,d,loaded,stable};
                    auto&prev=w.previous;
                    bool adj=prev.t>warm&&prev.old==val&&old!=val&&!w.paired;
                    if(roi&&adj)for(auto*t:{&total,&pcs[pc]}){
                        t->adjacent++;t->no_rd+=w.reads==prev.reads;
                        t->adj_one+=d&&prev.d==-d;
                        t->adj32+=i-prev.t<=32;t->adj128+=i-prev.t<=128;t->adj512+=i-prev.t<=512;
                    }
                    w.paired=adj;
                    if(!d)w.stack.clear();
                    else if(!w.stack.empty()&&w.stack.back().d==-d){
                        auto start=w.stack.back();w.stack.pop_back();
                        assert(start.old==val);
                        if(roi&&start.t>warm)for(auto*t:{&total,&pcs[pc]}){
                            t->pair++;
                            t->ref+=d<0&&val>0&&val<(1u<<29);
                            t->pair32+=i-start.t<=32;t->pair128+=i-start.t<=128;t->pair512+=i-start.t<=512;t->pair2048+=i-start.t<=2048;
                            t->st32+=stores-start.stores<=32;t->st64+=stores-start.stores<=64;
                            t->both+=loaded&&start.load;t->sameins+=loaded==i&&start.load==start.t;
                            t->noother+=w.reads-start.reads<=1;
                            t->trained+=stable&&start.stable;
                            t->overlap+=w.reads==start.reads;
                        }
                    }else{
                        if(w.stack.size()>=128)w.stack.erase(w.stack.begin(),w.stack.begin()+64);
                        w.stack.push_back(now);
                    }
                    w.previous=known?now:Delta{};w.layout=layout;w.id=i;
                }
                w.seen|=layout;w.data=(w.data&~(mask<<(b*8)))|(val<<(b*8));
                p+=len;
            }
        }
    }
    vector<pair<U,Counters>>xs(pcs.begin(),pcs.end());
    sort(xs.begin(),xs.end(),[](auto&x,auto&y){return x.second.unit>y.second.unit;});
    xs.insert(xs.begin(),{0,total});
    int printed=0;
    for(auto&[pc,c]:xs){
        cout<<argv[2]<<','<<n-warm<<','<<pc;c.print();cout<<'\n';
        if(++printed>=9)break;
    }
}
