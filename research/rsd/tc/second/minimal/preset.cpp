// Separate from any state-minimization code. Drive the actual single-bit RTL.
#include "VPreset.h"
#include "verilated.h"
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <utility>
using Word=std::uint64_t;
using Past=std::bitset<191>;
#define REQUIRE(x) do { if (!(x)) {std::fprintf(stderr,"Preset failure line %d: %s\n",__LINE__,#x);std::abort();} } while(0)

// Input words are chronological, least significant bit first.
static bool symbol(unsigned phase,unsigned t) {return (phase>>(t%12))&1;}
static bool earlier(unsigned phase,unsigned i) {return symbol(phase,11-i%12);}
static Past periodic(unsigned phase,int length) {
    Past w;
    for(int i=0;i<length;i++) w[i]=earlier(phase,i);
    if(length<191) w[length]=!earlier(phase,length);
    return w;
}
static Word encode(const Past &w) {
    Word h=(w & Past(~Word(0))).to_ullong();
    int n=12;
    while(n<191 && w[n]==w[n-12]) n++;
    if(n>=64) h^=Word(191-n)<<56;
    else if(n>=56) h=(h & ~(Word(1)<<63)) | Word(!w[3])<<63;
    return h;
}
static unsigned fold(Word h) {
    unsigned row=0;
    for(int b=0;b<8;b++) row^=(h>>(8*b))&255;
    return row;
}
static Word repeated(unsigned phase) {
    Word h=0;
    for(int i=0;i<64;i++) h|=Word(earlier(phase,i))<<i;
    return h;
}
struct Trial {
    VPreset dut;
    unsigned steps=0,ageEdges=0,breaks=0,marker=0,stub=0,rich=0;
    Word push(Word h,bool y) {
        ++steps;
        dut.h=h;dut.y=y;dut.eval();
        REQUIRE(dut.row==fold(h));
        return dut.successor;
    }
    void countdowns(unsigned phase) {
        // Every possible rich state and both outgoing edges. Compare the
        // continue and break outcomes to a direct scan of a 191-bit past.
        Word templ=repeated(phase);
        bool y=symbol(phase,0);
        for(int a=0;a<=127;a++) {
            Past w=periodic(phase,191-a);
            Word h=encode(w);
            REQUIRE(h==(templ^(Word(a)<<56)));
            w<<=1; w[0]=y;
            REQUIRE(push(h,y)==encode(w));
            w[0]=!y;
            REQUIRE(push(h,!y)==encode(w));
            ageEdges+=2;
        }
        // Signatures include time zero. The most recent 63 entries go in hi.
        std::array<std::pair<Word,Word>,128> sig{};
        for(int a=0;a<=127;a++) {
            Word h=templ^(Word(a)<<56);
            for(int t=0;t<=126;t++) {
                unsigned parity=fold(h)&1;
                if(t<64) sig[a].first|=Word(parity)<<t;
                else sig[a].second|=Word(parity)<<(t-64);
                if(t<126) h=push(h,symbol(phase,t));
            }
        }
        REQUIRE(sig[125].first==sig[127].first);
        REQUIRE((sig[125].second^sig[127].second)==(Word(1)<<62));
        std::sort(sig.begin(),sig.end());
        REQUIRE(std::adjacent_find(sig.begin(),sig.end())==sig.end());
        // Every way to leave the required 126-input prefix early merges
        // these states with no distinguishing pair of observed bits.
        Word left=templ^(Word(125)<<56), right=templ^(Word(127)<<56);
        for(int t=0;t<126;t++) {
            REQUIRE(((fold(left)^fold(right))&0x81)==0);
            bool bit=symbol(phase,t);
            REQUIRE(push(left,!bit)==push(right,!bit)); ++breaks;
            left=push(left,bit);
            right=push(right,bit);
        }
        REQUIRE(((fold(left)^fold(right))&0x81)==1);
        // The special short prefix of length 63 differs from a rich state.
        Word marked=encode(periodic(phase,63));
        REQUIRE(((fold(marked)^fold(templ))&128)!=0);
        ++marker;
    }
    void generalized(unsigned phase) {
        Word templ=repeated(phase);
        for(unsigned m=2;m<=6;m++) {
            unsigned delta=1u<<m;
            unsigned mask=128+delta-1;
            Word left=templ^(Word(127-delta)<<56),right=templ^(Word(127)<<56);
            for(unsigned t=0;t<128-delta;t++) {
                REQUIRE(((fold(left)^fold(right))&mask)==0);
                bool bit=symbol(phase,t);
                REQUIRE(push(left,!bit)==push(right,!bit));
                left=push(left,bit);
                right=push(right,bit);
            }
            REQUIRE(((fold(left)^fold(right))&mask)==delta-1);
        }
    }
    void forced(unsigned phase,int i,std::mt19937_64 &rng) {
        // Construct histories with first raw difference i for which this
        // periodic word is the selected witness. Random older tails differ.
        int t=63-i;
        Past a,b;
        for(int j=0;j<191;j+=64) {a|=Past(rng())<<j;b|=Past(rng())<<j;}
        if(i<8) {
            for(int j=0;j<i;j++) a[j]=earlier(phase,j);
        } else {
            // Position max(t,12) is old, its period mate is new.
            int j=std::max(t,12);
            a[j-t]=!symbol(phase,t+11-j);
        }
        // Force occasional rich or short inputs before the test, retaining
        // the required new mismatch or shared newest i bits.
        if(i<=55 && (phase%4==0)) {
            unsigned start=phase;
            if(i>=8) start^=1u<<(11-(std::max(t,12)-t));
            a=periodic(start,64+phase%128);++rich;
        } else if(i>=56 && (phase%4==1)) {
            unsigned start=phase^(1u<<(11-(12-t)));
            a=periodic(start,56);++stub;
        } else if(i>=56) {
            a[20]=!a[8]; // force a literal low 56 for both histories
        }
        for(int j=0;j<i;j++) b[j]=a[j];
        b[i]=!a[i];
        if(i==56 && phase%4==1) b[57]=!b[45]; // keep the opposite side short too
        Word x=encode(a),z=encode(b);
        REQUIRE(((x^z)&((Word(1)<<i)-1))==0);
        REQUIRE(((x^z)>>i)&1);
        for(int k=0;k<t;k++) {
            bool y=symbol(phase,k);
            x=push(x,y);z=push(z,y);
            a<<=1;a[0]=y;b<<=1;b[0]=y;
        }
        REQUIRE(x==encode(a) && z==encode(b));
        REQUIRE(((fold(x)^fold(z))&128)!=0);
        if(i>=8) REQUIRE((x^z)==(Word(1)<<63));
        else REQUIRE((x^z)>>63);
    }
};
int main(int argc,char **argv) {
    Verilated::commandArgs(argc,argv);
    Trial trial;
    std::mt19937_64 random(6719);
    for(unsigned phase=0;phase<4096;phase++) {
        trial.countdowns(phase);
        trial.generalized(phase);
        for(int i=0;i<=62;i++) trial.forced(phase,i,random);
    }
    // The two hard pairs for phases 0 and 1 have identical initial
    // observations, but require opposite first inputs.
    for(unsigned p=0;p<2;p++) for(int a:{125,127}) {
        Word h=repeated(p)^(Word(a)<<56);
        REQUIRE((fold(h)&0x81)==1);
        REQUIRE(symbol(p,0)==bool(p));
    }
    for(bool y:{false,true}) {
        REQUIRE(trial.push(0,y)==trial.push(Word(1)<<56,y));
        REQUIRE(trial.push(1,y)==trial.push(1|(Word(1)<<63),y));
    }
    REQUIRE((fold(0)^fold(Word(1)<<56))==1);
    REQUIRE((fold(1)^fold(1|(Word(1)<<63)))==128);
    std::printf("PASS phases=4096 countdowns_per_phase=128 unique_signatures_per_phase=128 rich_edges=%u\n",trial.ageEdges);
    std::printf("PASS hard_pairs=4096 first_difference=126 early_break_mergers=%u\n",trial.breaks);
    std::printf("PASS conflicting_adaptive_phases=2 additional_hard_pairs=%u m=2,3,4,5,6\n",4096*5);
    std::printf("PASS directed_pairs=%u forced_rich=%u forced_short=%u marker_pairs=%u\n",4096*63,trial.rich,trial.stub,trial.marker);
    std::printf("PASS single_bit_counterexamples=2 rtl_steps=%u\n",trial.steps);
}
