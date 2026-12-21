// Correct-path upper bound. No data fetch and no feedback from an override.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <deque>
#include <map>
#include <tuple>
using U=uint32_t;
struct Event {U pc,word,next,rd,v,f;};
struct Load {U idx=0,pc=0,addr=0,size=0;};
struct Sample {U idx,pc,side,other,value;Load src;bool outcome,miss;};
static U version[131072]{};
constexpr U base=0x80000000u;
static bool live(Load s){
    if(s.addr<65536)return true;
    assert(s.size&&s.addr>=base&&s.addr-base<=131072-s.size);
    for(U i=0;i<s.size;i++)if(version[s.addr-base+i]>s.idx)return false;
    return true;
}
static bool compare(U code,U a,U b){
    switch(code){
    case 0:return a==b;
    case 1:return a!=b;
    case 4:return int32_t(a)<int32_t(b);
    case 5:return int32_t(a)>=int32_t(b);
    case 6:return a<b;
    case 7:return a>=b;
    default:assert(false);return false;
    }
}
using Key=std::array<U,5>;
struct Test {
    std::map<Key,Sample> store;
    const char *name; bool filter,operand,finite;
    U delay;bool reuse,pc_only;
    U available=0,available_saved=0,available_harm=0;
    std::deque<Sample> pending;
    U hits=0,fix=0,harm=0,changed=0,others=0,reject=0,dropped=0,aliases=0,trained=0;
    Test(const char *n,bool f,bool o,bool bounded,U lag,bool value=false,bool pc=false):name(n),filter(f),operand(o),finite(bounded),delay(lag),reuse(value),pc_only(pc){}
    Key full(const Sample& a)const{if(pc_only)return {a.pc,0,0,0,0};return {a.pc,a.src.pc,a.side,a.src.addr,operand?a.other:0u};}
    Key lookup(const Sample& a)const{
        if(!finite)return full(a);
        U v=(a.pc>>2)^(a.src.pc<<1)^(a.side<<6)^a.src.addr^(operand?a.other:0u);
        return {(v^(v>>7)^(v>>14)^(v>>21)^(v>>28))&127u,0,0,0,0};
    }
    void train(const Sample& a){
        if(filter&&!live(a.src)){dropped++;return;}
        store.insert_or_assign(lookup(a),a);trained++;
    }
    void advance(U now){
        while(!pending.empty()&&pending.front().idx+delay<=now){
            train(pending.front());pending.pop_front();
        }
    }
    void take(const Sample& a,U fun,bool other_before){
        auto it=store.find(lookup(a));
        if(it!=store.end()){
            const auto& prev=it->second;
            if(full(prev)!=full(a)){assert(finite);aliases++;}
            else if(filter&&(!live(prev.src)||!live(a.src)))reject++;
            else{
                hits++;
                changed+=a.value!=prev.value;
                others+=a.other!=prev.other;
                assert(!filter||a.value==prev.value);
                assert(!operand||a.other==prev.other);
                bool prediction=prev.outcome;
                if(reuse)prediction=a.side?compare(fun,a.other,prev.value):compare(fun,prev.value,a.other);
                bool valid=a.outcome==prediction;
                if(other_before&&prev.idx+delay<=a.src.idx){
                    available++;available_saved+=a.miss&&valid;available_harm+=!a.miss&&!valid;
                }
                if(reuse&&filter)assert(valid);
                assert(!(operand&&filter)||valid);
                fix+=a.miss&&valid;
                harm+=!a.miss&&!valid;
            }
        }
        if(delay)pending.push_back(a);else train(a);
    }
};
static int sign(U u){return int((u&2047u))-int(u&2048u);}
int main(int argc,char**argv){
    assert(argc==2);
    auto m=fopen(argv[1],"r");assert(m);
    U ord=0,pc=0;int w=fscanf(m,"%u %u",&ord,&pc);
    std::array<U,32> v{},last{};
    std::array<Load,32> producer{};
    U n=0,cond=0,wrong=0,direct=0,both=0,err=0,stale=0,early=0,late_err=0;
    Test tests[]={{"address",false,false,false,0},{"operand",false,true,false,0},{"stable",true,false,false,0},
                  {"full",true,true,false,0},{"direct128",true,true,true,0},
                  {"lag64",true,true,false,64},{"direct128lag64",true,true,true,64},
                  {"pc",false,false,false,0,false,true},
                  {"value",true,false,false,0,true},{"valueLag",true,false,false,64,true},
                  {"value128",true,false,true,0,true},{"value128lag64",true,false,true,64,true},
                  {"valueSameKey",true,true,true,64,true},{"valueUnsafe",false,false,false,0,true}};
    Event e;
    while(fread(&e,sizeof(e),1,stdin)){
        ++n;
        for(auto& t:tests)if(t.delay)t.advance(n);
        bool miss=w==2&&ord+1==n;
        if(miss){
            assert(pc==e.pc && (e.f&1));
            wrong++;w=fscanf(m,"%u %u",&ord,&pc);
        }
        U i=e.word,a=(i>>15)&31,b=(i>>20)&31,op=i&127,fun=(i>>12)&7;
        Load result{};
        if(op==3||op==35){
            U imm=op==3?i>>20:((i>>25)<<5)|((i>>7)&31);
            U addr=v[a]+U(sign(imm)),len=1u<<(fun&3);
            assert(!(addr&(len-1))&&len<=4);
            if(op==3){
                assert((addr<65536&&addr+len<=65536)||(addr>=base&&addr-base<=131072-len));
                result=Load{n,e.pc,addr,len};
            }else{
                assert(addr>=base&&addr-base<=131072-len);
                for(U j=0;j<len;j++)version[addr-base+j]=n;
            }
        }
        if(op==99){
            cond++;
            bool y=e.f&2;
            assert((e.f&1)&&y==compare(fun,v[a],v[b]));
            bool left=producer[a].idx&&n-producer[a].idx<=32,right=producer[b].idx&&n-producer[b].idx<=32;
            if(left||right){
                bool side=right&&(!left||producer[b].idx>producer[a].idx);
                U os=side?a:b,src=side?b:a;
                Load l=producer[src];
                Sample sample{n,e.pc,unsigned(side),v[os],v[src],l,y,miss};
                direct++;err+=miss;both+=left&&right;stale+=!live(l);
                early+=last[os]<l.idx;
                late_err+=miss&&last[os]>=l.idx;
                for(auto& t:tests)t.take(sample,fun,last[os]<l.idx);
            }
        }
        if(e.rd){
            assert(e.rd<32);
            v[e.rd]=e.v;producer[e.rd]=result;last[e.rd]=n;
        }
    }
    assert(feof(stdin)&&w==EOF);
    for(auto const& t:tests){
        assert(t.trained+t.dropped+t.pending.size()==direct);
        printf("%s,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%zu,%u,%u,%u\n",t.name,n,cond,wrong,direct,err,both,stale,early,late_err,t.hits,t.fix,t.harm,t.changed,t.others,t.reject,t.aliases,t.trained,t.dropped,t.pending.size(),t.available,t.available_saved,t.available_harm);
    }
}
