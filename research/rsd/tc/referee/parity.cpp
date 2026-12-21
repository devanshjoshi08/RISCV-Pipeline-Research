// Direct pre-event stream scan, no dependency on the predictor implementation.
#ifdef NDEBUG
#error enable assertions
#endif
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>

using U = unsigned;
constexpr U bit(U j) { return 1u<<j; }
constexpr U mask(U j) { return bit(j)-1; }
using Past = std::bitset<157>;
using Keys = std::array<U,5>;
constexpr const char* names[]={"baseline","parity","failed5","fixed5","fixed6"};
using Histogram = std::array<std::uint64_t,5>;
struct Counts { std::uint64_t pairs=0; Histogram aliases{}; };
static U encode(const Past& past,U p){
    U x=0;
    for(U i=0;i<30;++i) x |= U(past[i])<<i;
    U i=p;
    while(i<157 && past[i]==past[i-p]) ++i;
    if(i<22) return x;
    if(i<30) return (x&mask(29))|(U(!past[29%p])<<29);
    return x ^ ((157-i)<<22);
}
static Keys keys(U x){
    // Columns are expressed in the 14-bit XOR fold basis. Match the
    // history-dependent parts of CompactTage's index and tag at fixed PC.
    Keys a{};
    while(x){
        U j=__builtin_ctz(x);
        x &= x-1;
        U original=bit(j%14);
        U reassigned=j==8 ? bit(3) : j==9 ? bit(4) :
                     j==12 ? bit(5) : j==13 ? bit(6) : original;
        a[0]^=original;
        a[1]^=original ^ ((j>=22 && j<=28) ? bit(7):0);
        a[2]^=j==0 ? bit(2):reassigned;
        a[3]^=reassigned ^ (j==28 ? bit(7):0);
        a[4]^=j==0 ? bit(2) : j==14 ? bit(7) : reassigned;
    }
    for(auto &f:a){
        U hi=f>>6, index=(f^hi^(hi>>6))&63;
        U tag=hi^((index<<1)|(index>>5));
        f=(tag<<6)|index;
        assert(f<bit(14));
    }
    return a;
}
static bool primitive(const std::string& word){
    return (word+word).find(word,1)==word.size();
}
static std::string template_string(U p,U w){
    std::string s;
    for(U i=0;i<p;++i) s+=char('0'+((w>>i)&1));
    return s;
}
static void episode(const std::string& word,U n,U detector,
                    Counts &like,Counts &unlike,bool truncated){
    U p=word.size();
    auto outcome=[&](U j){return U((word[j%p]=='1')^(j==n));};
    Past past;
    for(U i=0;i<157;i++) past[i]=outcome(n-(i%(n+1)));
    U h[158];
    for(U j=0;j<=n;++j){
        h[j]=encode(past,detector);
        past<<=1;
        past[0]=outcome(j);
    }
    assert(encode(past,detector)==h[0]);
    if(!truncated) assert((n+1)%p==0);
    for(U j=0;j<n;++j){
        if(outcome(j)==outcome(n)) continue;
        bool same=(n-j)%p==0;
        if(!same && truncated) continue;
        Counts &c = same?like:unlike;
        ++c.pairs;
        // The complete key functions are affine at fixed PC.
        auto diff=keys(h[j]^h[n]);
        for(U a=0;a<diff.size();++a) if(!diff[a] && !c.aliases[a]++)
            std::cout<<"alias "<<names[a]<<" detector="<<detector
                     <<" template="<<word<<" n="<<n<<" j="<<j
                     <<" same_phase="<<same<<" truncated="<<truncated
                     <<" body=0x"<<std::hex<<h[j]<<" exit=0x"<<h[n]<<std::dec<<"\n";
    }
}
static void report(const char *label,const Counts &c){
    std::cout<<label<<" pairs="<<c.pairs;
    for(U i=0;i<5;++i) std::cout<<" "<<names[i]<<"="<<c.aliases[i];
    std::cout<<"\n";
}
static void algebra(){
    for(U i=0;i<5;i++){
        std::bitset<16384> ages, phases, both;
        for(U tail=0;tail<128;++tail)ages[keys(tail<<22)[i]]=true;
        U aliases=0;
        for(U j=0;j<30;++j){
            U deviation=bit(j);
            if(j==10 || j==11 || (j>=22 && j<=28)) deviation|=bit(29);
            aliases+=ages[keys(deviation)[i]];
        }
        for(U seed=0;seed<4096;++seed){
            U r=seed|(seed<<12)|((seed&63)<<24);
            phases[keys(r)[i]]=true;
            for(U tail=0;tail<128;++tail) both[keys(r^(tail<<22))[i]]=true;
        }
        std::cout<<names[i]<<" age_keys="<<ages.count()<<" short_aliases="<<aliases
                 <<" phase_keys="<<phases.count()<<" full_keys="<<both.count()<<"\n";
        assert(ages.count()==128 && phases.count()==4096 && both.count()==16384);
        assert(aliases==(i==0 ? 6u : i==2 ? 1u : 0u));
    }
}
int main(){
    algebra();
    Counts same,other,p2,ignored,misaligned;
    U seeds=0,episodes=0;
    for(U p:{1,2,3,4,6,12})for(U w=0;w<bit(p);++w){
        std::string word=template_string(p,w);
        if(!primitive(word))continue;
        ++seeds;
        for(U n=30;n<=157;++n) if((n+1)%p==0){
            ++episodes;
            episode(word,n,12,same,other,false);
            if(p==1)episode(word,n,2,p2,ignored,false);
        }
    }
    assert(seeds==4096);
    std::cout<<"P12 aligned phases="<<seeds<<" episodes="<<episodes<<"\n";
    report("P12 same phase",same);
    report("P12 different phase, conflicting label",other);
    report("P2 uniform runs",p2);
    assert(same.aliases[0]>0 && !same.aliases[1] && same.aliases[2]>0);
    assert(!same.aliases[3] && !same.aliases[4]);
    assert(!p2.aliases[1] && p2.aliases[3]>0 && p2.aliases[4]>0);
    // Stop after one witness per repair on deliberately restarted truncated
    // words. No rate is inferred from this search.
    for(U p:{2,3,4,6,12})for(U w=0;w<bit(p);++w){
        std::string word=template_string(p,w);
        if(!primitive(word))continue;
        for(U n=30;n<=157;++n)if((n+1)%p){
            episode(word,n,12,misaligned,ignored,true);
            if(misaligned.aliases[1] && misaligned.aliases[3] && misaligned.aliases[4])
                return 0;
        }
    }
}
