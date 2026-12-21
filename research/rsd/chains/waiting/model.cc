#include "../frontier/timing.hpp"
#include <map>
#include <queue>
using Key=std::pair<U,bool>;
struct Result {
    long long flips=0,wrong=0,timely=0,saved=0,harm=0,reduced=0;
    void add(const Result &a){
        flips+=a.flips;wrong+=a.wrong;timely+=a.timely;saved+=a.saved;harm+=a.harm;reduced+=a.reduced;
    }
};
struct Record {
    int signed_all=0,signed_late=0;
    bool last=false;
    Result acc;
};
struct Pending {
    I end,order;
    Record *r;
    bool wrong,survived;
    bool operator<(const Pending &b)const{return std::tie(end,order)>std::tie(b.end,b.order);}
};
struct Test {
    I age;
    std::map<Key,Record> table;
    std::priority_queue<Pending> pending;
    std::array<Result,6> out{};
    explicit Test(I d):age(d){}
    void see(I id,const Event &e,bool scored){
        I now=e.fetch()+age;
        while(!pending.empty()&&pending.top().end<now){
            auto a=pending.top();pending.pop();
            auto train=[&](int &x){x=std::clamp(x+(a.wrong?1:-1),-7,7);};
            train(a.r->signed_all);
            if(a.survived){train(a.r->signed_late);a.r->last=a.wrong;}
        }
        bool wrong=bool(e.cost),survive=e.ex()>now;
        bool taken=(e.fields>>52)&1;
        auto &r=table[{e.pc,taken!=wrong}];
        if(scored&&survive){
            long long life=e.ex()-e.fetch(),rem=life-age;
            Result a{1,wrong,wrong&&rem>4,wrong?std::max(0LL,rem-4):0,wrong?0:life+4,wrong?0:rem+4};
            out[0].add(a);
            if(r.signed_late>=4)out[1].add(a);
            if(r.signed_all>=4)out[2].add(a);
            if(r.last)out[3].add(a);
            r.acc.add(a);
        }
        pending.push({e.ex(),id,&r,wrong,survive});
    }
    void print(){
        for(auto &[k,r]:table){
            if(r.acc.saved>r.acc.harm)out[4].add(r.acc);
            if(r.acc.saved>r.acc.reduced)out[5].add(r.acc);
        }
        for(auto a:out)printf("%u %lld %lld %lld %lld %lld %lld\n",age,a.flips,a.wrong,a.timely,a.saved,a.harm,a.reduced);
    }
};
int main(){
    I arch=0,prev=0,cond=0,wrong=0,total=0;
    Event e;
    Test tests[]={Test(16),Test(32),Test(64)};
    while(fread(&e,sizeof e,1,stdin)){
        arch+=e.end();
        if(e.kind()!=3)continue;
        assert(e.end()&&e.fetch()>=prev&&bool(e.cost)==bool((e.fields>>51)&1));
        if(arch>400000){cond++;wrong+=bool(e.cost);total+=e.cost;}
        prev=e.fetch();
        for(auto &s:tests)s.see(arch,e,arch>400000);
    }
    assert(feof(stdin)&&arch==2400000);
    printf("%u %u %u\n",cond,wrong,total);
    for(auto &s:tests)s.print();
}
