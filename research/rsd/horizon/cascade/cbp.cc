// Correct-path pairs only. No inferred outcomes on a skipped path.
#include <cstdint>
#include <vector>
#include <bitset>
#include <cassert>
#include <cstdio>
#include <map>
#include <array>
#include <cstring>
using U=unsigned;
using W=uint64_t;
using B=unsigned char;
using Reg=std::bitset<66>;
struct Pair {W a,t; U gap; bool first,second,distinct,load,prior;};
int main(int argc,char** argv) {
    assert(argc==2);
    FILE *f=fopen(argv[1],"rb");
    assert(f);
    std::vector<B> data(100000000);
    size_t size=fread(data.data(),1,data.size(),stdin),pos=0;
    assert(feof(stdin));
    auto byte=[&](){assert(pos<size);return data[pos++];};
    auto word=[&](){W x=0;for(U k=0;k<8;++k)x|=W(byte())<<(8*k);return x;};
    std::map<W,W> targets;
    std::vector<Pair> pairs;
    U lastLoad[66]{};
    Reg src,load;
    W a=0;
    U history=0,last=0,cond=0,err=0,warm=0;
    bool miss=false;
    for(U i=1;i<=2400000;++i) {
        W pc=word();
        B op=byte();
        assert(op<12 && op!=8);
        if(op==1 || op==2) pos+=10+(op==2);
        bool control=(op>=3 && op<=5)||op>=9;
        bool taken=control && byte();
        W t=taken?word():pc+4;
        Reg inputs;
        U n=byte();
        for(U j=0;j<n;++j) {
            B r=byte();
            assert(r<=65);
            if(r!=65) inputs.set(r);
        }
        U outs=byte(), bytes=0;
        Reg loaded;
        if(op==3) for(U k=0;k<65;++k) if(inputs[k] && lastLoad[k] && i-lastLoad[k]<=8) loaded.set(k);
        for(U j=0;j<outs;++j) {
            B r=byte(); assert(r<=65);
            bytes+=r>=32&&r<64 ? 16:8;
            lastLoad[r]=op==1?i:0;
        }
        pos+=bytes;
        if(last && (i-last>4 || pc!=a+4*(i-last))) last=0;
        if(op!=3) {if(control)last=0;continue;}
        U low,h;
        assert(fread(&low,4,1,f)==1 && fread(&h,4,1,f)==1);
        int code=fgetc(f);
        assert(code>=0 && code<4 && low==U(pc) && h==history && (code&1)==taken);
        history=((history<<1)|taken)&0x3fffffff;
        bool wrong=(code>>1)!=taken;
        bool prior=last && taken && targets.count(a) && targets.count(pc);
        if(taken) {
            auto add=targets.emplace(pc,t);
            assert(add.first->second==t && t!=pc+4);
        }
        if(i<=400000) {++warm;continue;}
        ++cond; err+=wrong;
        if(last && taken && (t<a || t>pc+4)) {
            pairs.push_back({a,t,i-last-1,miss,wrong,(src&~inputs).any(),(load&~inputs).any(),prior});
        }
        last=taken?0:i; a=pc; src=inputs; load=loaded; miss=wrong;
    }
    assert(pos==size && fgetc(f)==EOF);
    fclose(f);
    printf("%u %u %u\n",warm,cond,err);
    // Retain ambiguous targets separately. 0 different, 1 verified, 2 unknown.
    std::map<std::array<unsigned,7>,U> summary;
    for(auto& q:pairs) {
        U status=targets.count(q.a)?(targets[q.a]==q.t):2;
        summary[{q.gap,status,q.first,q.second,q.distinct,q.load,q.prior}]++;
    }
    for(auto& [key,m]:summary) {
        for(U x:key) printf("%u ",x);
        printf("%u\n",m);
    }
}
