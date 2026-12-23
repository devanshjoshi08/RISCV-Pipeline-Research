#include "../../frontier/trace.hh"
#include <algorithm>
#include <arm_neon.h>
#include <bit>
#include <iostream>
#include <map>
#include <set>
#include <tuple>
#include <unordered_set>
#include <vector>
using namespace std;
struct Rule{
    const char*name;
    int arity;
    Val(*apply)(Val,Val,Val);
};
// For unary and binary expressions a, b are the original input words in trace
// operand order. For ternary expressions c is the old destination, a and b are
// the other two sources in their original order.
#define W(z,f) Rule{#f,z,[](Val a,Val b,Val c){return bit_cast<Val>(f);}}
#define A bit_cast<Unsigned>(a)
#define Bv bit_cast<Unsigned>(b)
#define C bit_cast<Unsigned>(c)
#define S bit_cast<Signed>(a)
#define T bit_cast<Signed>(b)
#define R bit_cast<Signed>(c)
#define CAST_SCOPE(UType,SType,...) {using Unsigned=UType;using Signed=SType;Rule q[]={__VA_ARGS__};ops.insert(ops.end(),begin(q),end(q));}
#define ARITH(bits,count,...) CAST_SCOPE(uint##bits##x##count##_t,int##bits##x##count##_t, \
    W(1,vabsq_s##bits(S)),W(1,vnegq_s##bits(S)),W(1,vcltzq_s##bits(S)),W(1,vcgtzq_s##bits(S)), \
    W(1,vceqzq_s##bits(S)),W(1,vclezq_s##bits(S)),W(1,vcgezq_s##bits(S)), \
    W(2,vaddq_u##bits(A,Bv)),W(2,vsubq_u##bits(A,Bv)),W(2,vshlq_s##bits(S,T)),W(2,vshlq_u##bits(A,T)), \
    W(2,vrshlq_s##bits(S,T)),W(2,vrshlq_u##bits(A,T)),W(2,vceqq_u##bits(A,Bv)), \
    W(2,vcgtq_s##bits(S,T)),W(2,vcgtq_u##bits(A,Bv)),W(2,vcltq_s##bits(S,T)),W(2,vcltq_u##bits(A,Bv)), \
    __VA_ARGS__)
#define SMALL(bits,count) ARITH(bits,count, \
    W(1,vclzq_u##bits(A)),W(1,vclsq_s##bits(S)), \
    W(2,vmulq_u##bits(A,Bv)),W(2,vmaxq_s##bits(S,T)),W(2,vmaxq_u##bits(A,Bv)), \
    W(2,vminq_s##bits(S,T)),W(2,vminq_u##bits(A,Bv)),W(2,vabdq_s##bits(S,T)),W(2,vabdq_u##bits(A,Bv)), \
    W(2,vhaddq_u##bits(A,Bv)),W(2,vrhaddq_u##bits(A,Bv)),W(2,vhaddq_s##bits(S,T)),W(2,vrhaddq_s##bits(S,T)), \
    W(3,vmlaq_u##bits(C,A,Bv)),W(3,vmlsq_u##bits(C,A,Bv)),W(3,vabaq_s##bits(R,S,T)),W(3,vabaq_u##bits(C,A,Bv)))
#define WIDE(bits,count,next,half) CAST_SCOPE(uint##bits##x##count##_t,int##bits##x##count##_t, \
    W(3,vabal_u##bits(bit_cast<uint##next##x##half##_t>(c),vget_low_u##bits(A),vget_low_u##bits(Bv))), \
    W(3,vabal_high_u##bits(bit_cast<uint##next##x##half##_t>(c),A,Bv)), \
    W(3,vabal_s##bits(bit_cast<int##next##x##half##_t>(c),vget_low_s##bits(S),vget_low_s##bits(T))), \
    W(3,vabal_high_s##bits(bit_cast<int##next##x##half##_t>(c),S,T)), \
    W(3,vmlal_s##bits(bit_cast<int##next##x##half##_t>(c),vget_low_s##bits(S),vget_low_s##bits(T))), \
    W(3,vmlal_high_s##bits(bit_cast<int##next##x##half##_t>(c),S,T)), \
    W(3,vmlal_u##bits(bit_cast<uint##next##x##half##_t>(c),vget_low_u##bits(A),vget_low_u##bits(Bv))), \
    W(3,vmlal_high_u##bits(bit_cast<uint##next##x##half##_t>(c),A,Bv)), \
    W(3,vmlsl_s##bits(bit_cast<int##next##x##half##_t>(c),vget_low_s##bits(S),vget_low_s##bits(T))), \
    W(3,vmlsl_high_s##bits(bit_cast<int##next##x##half##_t>(c),S,T)), \
    W(3,vmlsl_u##bits(bit_cast<uint##next##x##half##_t>(c),vget_low_u##bits(A),vget_low_u##bits(Bv))), \
    W(3,vmlsl_high_u##bits(bit_cast<uint##next##x##half##_t>(c),A,Bv)))
static vector<Rule> enumerate_rules(){
    vector<Rule>ops;
    CAST_SCOPE(uint8x16_t,int8x16_t,W(1,vmvnq_u8(A)),W(1,vcntq_u8(A)),
        W(2,veorq_u8(A,Bv)),W(2,vorrq_u8(A,Bv)),W(2,vandq_u8(A,Bv)),
        W(2,vbicq_u8(A,Bv)),W(2,vornq_u8(A,Bv)),W(3,vbslq_u8(C,A,Bv)),
        W(3,vbslq_u8(Bv,A,C)),W(3,vbslq_u8(Bv,C,A)))
    SMALL(8,16)
    SMALL(16,8)
    SMALL(32,4)
    ARITH(64,2,)
    WIDE(8,16,16,8)
    WIDE(16,8,32,4)
    WIDE(32,4,64,2)
    return ops;
}
#undef A
#undef Bv
#undef C
#undef S
#undef T
#undef R
static const auto options=enumerate_rules();
struct Sample{
    Val src[3]{},out{};
    int self=0,n=0;
    Val input(int i)const{return src[i];}
    bool check(int k)const{
        auto rule=options.at(k);assert(rule.arity==n);
        return rule.apply(input(0),input(1),input(2))==out;
    }
    array<U,6> key(int side)const{
        array<U,6> x={src[0].lo,src[0].hi,src[1].lo,src[1].hi,src[2].lo,src[2].hi};
        x[2*self+side]=0;
        return x;
    }
};
struct Pair{
    U prior=0;
    Val out{};
};
struct Evidence{
    int known=0,unknown=0,errors=0,roi=0,miss_roi=0,first_bad=-1;
    bool bad_shape=false;
    int changes[2]{};
    map<array<U,6>,Pair> records[2];
    unordered_set<U> distinct[2];
    void observe(const Sample&x){
        for(int k=0;k<2;k++){
            U y=k?x.out.hi:x.out.lo;
            if(distinct[k].size()<16)distinct[k].insert(y);
            if(changes[k]>=16)continue;
            U prev=k?x.src[x.self].hi:x.src[x.self].lo;
            auto [it,fresh]=records[k].emplace(x.key(k),Pair{prev,x.out});
            auto&p=it->second;
            if(!fresh&&p.prior!=prev){
                bool changed=k?x.out.hi!=p.out.hi:x.out.lo!=p.out.lo;
                bool stable=k?x.out.lo==p.out.lo:x.out.hi==p.out.hi;
                if(changed&&stable)changes[k]++;
            }
            if(changes[k]>=16)records[k].clear();
        }
    }
};
struct Site{
    int signature=-1;
    vector<int> candidates;
    Evidence train,test;
    bool select()const{
        return train.known>=64&&!candidates.empty()&&!train.bad_shape&&
               train.distinct[0].size()>=16&&train.distinct[1].size()>=16;
    }
    bool strict()const{return select()&&train.changes[0]&&train.changes[1];}
};
static bool eligible(const Rec&r,int&key,int&self){
    if(r.kind!=6||r.nout!=1||r.out[0]<32||r.out[0]>=64||r.nin==0||r.nin>3)return false;
    key=r.nin*32+r.out[0]-32;self=-1;
    for(int q=0;q<r.nin;q++){
        if(r.in[q]<32||r.in[q]>=64)return false;
        key=key*32+r.in[q]-32;
        if(r.in[q]==r.out[0]){
            if(self>=0)return false;
            self=q;
        }
    }
    return self>=0;
}
static void run(const char*path,bool training,map<U,Site>&sites){
    Source in(path);Rec r;Val value[Regs]{};bool known[Regs]{};
    int n=0;unordered_set<U> rejected;
    while(in.read(r)){
        int signature=-1,self=-1;
        bool ok=eligible(r,signature,self);
        if(training&&!ok)rejected.insert(r.pc);
        if((training&&ok)||(!training&&sites.count(r.pc))){
            auto&s=sites[r.pc];auto&e=training?s.train:s.test;
            if(s.signature<0){assert(training);s.signature=signature;}
            if(!ok||s.signature!=signature){
                e.bad_shape=true;if(!training){e.errors++;e.miss_roi+=n>=400000;}
            }else{
                e.roi+=n>=400000;
                Sample x;x.out=r.v[0];x.n=r.nin;
                bool all=true;
                for(int q=0;q<r.nin;q++)all&=known[r.in[q]];
                if(!all)e.unknown++;
                else{
                    int next=0;
                    for(int q=0;q<r.nin;q++)if(q!=self||r.nin!=3)x.src[next++]=value[r.in[q]];
                    x.self=r.nin==3?2:self;
                    if(r.nin==3)x.src[2]=value[r.in[self]];
                    e.known++;
                    if(training){
                        if(e.known==1)for(int k=0;k<int(options.size());k++)if(options[k].arity==x.n)s.candidates.push_back(k);
                        erase_if(s.candidates,[&](int k){return !x.check(k);});
                    }
                    if(!s.candidates.empty()){
                        if(!training&&!x.check(s.candidates.front())){
                            e.errors++;e.miss_roi+=n>=400000;
                            if(e.first_bad<0)e.first_bad=n;
                        }
                        e.observe(x);
                    }
                }
            }
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){value[r.out[j]]=r.v[j];known[r.out[j]]=true;}
        n++;
    }
    assert(n==2400000);
    if(training){
        for(U p:rejected)sites.erase(p);
        erase_if(sites,[](auto&v){return !v.second.select();});
    }
}
int main(int argc,char**argv){
    assert(argc==4);
    map<U,Site> sites;run(argv[1],true,sites);run(argv[2],false,sites);
    cout<<"name,pc,signature,options,candidates,op,strict,train,unknown,lo_pairs,hi_pairs,test,missing,errors,first_bad,bad_shape,roi,roi_errors,test_lo_pairs,test_hi_pairs\n";
    for(auto&[pc,s]:sites){
        auto&t=s.train;auto&v=s.test;
        string op=options[s.candidates.front()].name;
        replace(op.begin(),op.end(),',',' ');
        cout<<argv[3]<<",0x"<<hex<<pc<<dec<<","<<s.signature<<","<<options.size()<<","<<s.candidates.size()<<","<<op<<","<<s.strict()<<","<<t.known<<","<<t.unknown<<","<<t.changes[0]<<","<<t.changes[1]<<","<<v.known<<","<<v.unknown<<","<<v.errors<<","<<v.first_bad<<","<<v.bad_shape<<","<<v.roi<<","<<v.miss_roi<<","<<v.changes[0]<<","<<v.changes[1]<<"\n";
    }
}
