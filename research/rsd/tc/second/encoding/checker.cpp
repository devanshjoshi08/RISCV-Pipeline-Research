// Independent integer oracle. Hold the complete capped binary stream,
// rescan the first mismatch, and fold integer chunks instead of RTL bits.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <iomanip>
#include <random>
#include <set>

using U = std::uint64_t;
using Keys = unsigned __int128;
using Stream = std::array<unsigned char,191>;
static std::mt19937_64 rng(847191);
static unsigned length12(const Stream &x) {
    for(unsigned j=12;j<x.size();++j) if(x[j]!=x[j-12]) return j;
    return 191;
}
static U literal(const Stream &x, unsigned width) {
    U q=0;
    while(width) q=2*q+x[--width];
    return q;
}
static U encode(const Stream &x, unsigned width, bool clip=false) {
    unsigned n=length12(x), k=width-8, c=width+127;
    if(clip) n=std::min(n,63u);
    if(n<k) return literal(x,width);
    if(n<width) return literal(x,width-1) | (U(1-x[(width-1)%12]) << (width-1));
    return literal(x,width) ^ (U(c-std::min(n,c))<<k);
}
static U state(const Stream &x,unsigned mode) {
    return mode==1 || mode==2 ? encode(x,64) : literal(x,64);
}
static unsigned fold(U value,unsigned bits) {
    unsigned q=0;
    while(value) { q ^= value & ((1u<<bits)-1); value >>= bits; }
    return q;
}
static unsigned hash_pair(unsigned pc,U h,unsigned len) {
    U rotate=(h>>1)|((h&1)<<(len-1));
    unsigned index=fold(pc&0xffffffu,8)^fold(h,8);
    unsigned tag=(pc&511u)^fold(h^rotate,9);
    return (tag<<8)|index;
}
static Keys keys(const Stream &x,unsigned pc,unsigned mode) {
    Keys v=0;
    for(unsigned width=64;width>=4;width>>=1) {
        U h=literal(x,width);
        if(width==64) h=state(x,mode);
        if(width==32 && mode>=2) h=encode(x,32,mode==3);
        v=(v<<17)|hash_pair(pc,h,width);
    }
    return v;
}
static void push(Stream &x,bool bit) {
    std::copy_backward(x.begin(),x.end()-1,x.end());
    x[0]=bit;
}
static Stream witness(unsigned motif,unsigned n) {
    Stream x{};
    for(unsigned i=0;i<x.size();++i)
        x[i]=i<=n ? ((motif>>(i%12))&1)^(i==n) : rng()&1;
    assert(length12(x)==n);
    return x;
}
static void put(Keys v) {
    std::cout<<U(v>>64)<<std::setw(16)<<std::setfill('0')<<U(v)<<" ";
}
int main() {
    for(unsigned len : {32u,64u}) {
        std::set<unsigned> indices,tags;
        for(U b=0;b<256;++b) {
            unsigned q=hash_pair(0,b<<(len-8),len);
            indices.insert(q&255);
            tags.insert(q>>8);
        }
        assert(indices.size()==256 && tags.size()==256);
        std::cerr<<"tap="<<len<<" distinct rows="<<indices.size()<<" tags="<<tags.size()<<" for high-byte differences\n";
    }
    assert(encode(Stream{},32,true)==0x60000000);
    assert(hash_pair(0,encode(Stream{},32,true),32)==0xa60);
    std::cerr<<"zero projection view=0x60000000 row delta=0x60 tag delta=0xa\n";
    unsigned cases=0,recovery_count=0,twice=0,train=0,normal=0;
    std::array<unsigned,4> read_delta{},write_delta{};
    std::cout<<std::hex;
    auto one=[&](Stream x,Stream s,unsigned pc,unsigned wpc,unsigned c) {
        auto bit=[c](unsigned i){return (c>>i)&1u;};
        auto field=[c](unsigned i){return (c>>i)&7u;};
        std::cout<<literal(x,64)<<" "<<literal(s,64)<<" "<<encode(x,64)<<" "<<encode(s,64)
                 <<" "<<pc<<" "<<wpc<<" "<<c<<" ";
        Stream r=x,t=s;
        if(bit(0)) {
            r=s;
            unsigned action=field(8);
            bool prior=bit(1)&&field(14)>field(11);
            if(prior) push(r,bit(2));
            if(action>=1&&action<=4) {
                push(r,action==2||action==4);
                twice+=prior;
            }
            ++recovery_count;
        } else if(bit(4)&&bit(5)&&!bit(6)) {
            push(r,bit(7));
            ++normal;
        }
        if(bit(1)&&bit(3)&&field(17)>field(11)) {
            push(t,bit(2));
            ++train;
        }
        for(unsigned m=0;m<4;++m) {
            auto rk=keys(r,pc,m),wk=keys(t,wpc,m);
            read_delta[m]+=rk!=keys(r,pc,0);
            write_delta[m]+=wk!=keys(t,wpc,0);
            std::cout<<state(r,m)<<" ";
            put(rk);put(wk);
        }
        std::cout<<"\n";
        ++cases;
    };
    one(Stream{},Stream{},0,0,0);
    for(unsigned i=0;i<8192;++i) {
        unsigned n=12+i%180;
        Stream x=witness(i%4096,n),s=witness((i*257+1)%4096,203-n);
        unsigned pc=rng()&0x7fffffffu;
        unsigned wpc=rng()&0x7fffffffu;
        unsigned c=(rng()&0xff8ffu)|((i%5)<<8);
        one(x,s,pc,wpc,c);
    }
    for(unsigned n=12;n<=191;++n)
        for(unsigned b=0;b<2;++b) {
            // Periods just below/at either threshold and either pushed bit.
            Stream x=witness(0xca5,n);
            one(x,x,0,0x7fffffffu,0x00030|(b<<7));
            one(x,x,0,0x7fffffffu,0xfc00bu|(b<<2)|((1+b)<<8));
        }
    std::cerr<<"vectors="<<cases<<" recovered="<<recovery_count<<" two_appends="<<twice
             <<" training_appends="<<train<<" normal_appends="<<normal<<"\n";
    for(unsigned m=0;m<4;++m) {
        assert(!m || (read_delta[m]&&write_delta[m]));
        std::cerr<<"mode="<<m<<" any changed key vs raw, fetch="<<read_delta[m]<<" training="<<write_delta[m]<<"\n";
    }
}
