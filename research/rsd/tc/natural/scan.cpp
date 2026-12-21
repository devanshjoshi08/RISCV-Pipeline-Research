// Inspect the correct-path conditional stream independently of RTL history.
#include "../../compact/tage.hpp"
#include "../theory/union.hpp"
#include <algorithm>
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
using U = uint32_t;
using V = uint64_t;
constexpr U W=0x3fffffffu, LOW=0x1fffffffu;
struct Event { U pc, raw, encoded, length; bool taken; };

static U encode(U raw, U n) {
    // n counts the uninterrupted suffix agreeing with shift 12.
    if (n<22) return raw;
    U pattern=((raw&4095u)*0x1001001u)&W;
    if (n<30) return (raw&LOW)|((~pattern)&(1u<<29));
    assert(raw==pattern);
    return raw ^ ((157-std::min(n,157u))<<22);
}

static U period(U raw) {
    for (U p:{1,2,3,4,6,12}) if (((raw^(raw>>p))& (W>>p))==0) return p;
    std::abort();
}

static U fold(U h, U change=0) {
    // Column maps expressed directly in terms of modified input bit numbers.
    U base=(h^(h>>14)^(h>>28))&16383;
    if (!change) return base;
    for (U j:{8,9,12,13}) if ((h>>j)&1)
        base^=(1u<<j)|(1u<<(j<10 ? j-5 : j-7));
    if (change==5) return base ^ (((h>>28)&1)<<7);
    assert(change==6);
    return base ^ ((h&1)*5) ^ (((h>>14)&1)*129);
}

// Built in scratch from the same learner with just the long-bank fold replaced.
#include "variants.hpp"

static V key(U pc, U h, bool taken) {
    return (V(pc)<<31)|(V(h)<<1)|taken;
}

static U candidates(U n) {
    switch(n) {
        case 93: return 1u|(1u<<14);
        case 125: return 1u<<13;
        case 141: return 1u<<12;
        case 155: return 1u<<9;
        case 156: return 1u<<8;
        default: return 0;
    }
}

static U optimum(const std::vector<Event> &events, U start, U mode) {
    // Unlimited fixed map, indexed separately per source and PC.
    std::vector<V> keys;
    keys.reserve(events.size()-start);
    for (U i=start; i<events.size(); ++i) {
        auto &e=events[i];
        U h=mode ? e.encoded : e.raw;
        if (mode>1) h=fold(h,mode==2?0:mode);
        keys.push_back(key(e.pc,h,e.taken));
    }
    std::sort(keys.begin(),keys.end());
    U bad=0;
    for (U i=0; i<keys.size();) {
        U a=i;
        while(i<keys.size() && keys[i]==keys[a]) ++i;
        U b=i;
        if (!(keys[a]&1)) while(i<keys.size() && keys[i]==keys[a]+1) ++i;
        bad+=std::min(b-a,i-b);
    }
    return bad;
}

static void scan(std::string group, std::string path, U warm, std::ostream &out) {
    std::ifstream in(path,std::ios::binary);
    std::string name=path.substr(path.rfind('/')+1);
    name.resize(name.size()-3);
    CompactTage raw_model,p12_model;
    Variant<6> wire_model;
    Variant<5> mix_model;
    PhaseUnion check(30,22,4096);
    U h_check=0, wire_bad=0, mix_bad=0;
    std::unordered_set<V> seen;
    std::vector<Event> events;
    U raw=0, n=158, prev=0, start=0, raw_bad=0, p12_bad=0, long_breaks=0, breaks=0;
    U pc=0,pos=0; uint8_t taken=0;
    while(in.read((char*)&pc,4)) {
        in.read((char*)&pos,4); in.read((char*)&taken,1);
        assert(in && !(pc&3) && pos>prev && taken<=1);
        prev=pos;
        const U i=events.size(), h=encode(raw,n);
        assert(h==h_check);
        const bool stop=taken!=((raw>>11)&1);
        if (pos<=warm) start++;
        else {
            const bool a=raw_model.predict(pc,raw)!=taken;
            const bool b=p12_model.predict(pc,h)!=taken;
            const bool c=wire_model.predict(pc,h)!=taken;
            const bool d=mix_model.predict(pc,h)!=taken;
            raw_bad+=a; p12_bad+=b;
            wire_bad+=c; mix_bad+=d;
            if (stop && n>=30 && i>n) {
                ++breaks;
                if (n>157) ++long_breaks;
                else {
                    U p=period(raw), jmin=i-n;
                    bool twin=false, lastp=false, last12=false, near=false, stationary=false;
                    bool clash=false, aligned=false, wire6=false, mix5=false;
                    bool samePC=true, splitPC=p>1, warmTwin=false, intact=false;
                    U special=0, anywhere=0, nearest=0;
                    for (U j=0; j<p; ++j)
                        for (U l=0; l<j; ++l)
                            splitPC &= events[jmin+j].pc!=events[jmin+l].pc;
                    splitPC &= events[jmin+n%p].pc==pc;
                    for (U j:{0,8,9,12,13,14}) if ((candidates(n)>>j)&1) {
                        const U prev=raw^(1u<<j);
                        assert(fold(prev)==fold(h));
                        assert(fold(prev,5)!=fold(h,5) && fold(prev,6)!=fold(h,6));
                        if (seen.count(key(pc,prev,!taken))) anywhere|=1u<<j;
                    }
                    for (U k=jmin; k<i; ++k) {
                        const auto &f=events[k];
                        samePC &= f.pc==pc;
                        splitPC &= f.pc==events[jmin+(k-jmin)%p].pc;
                        if (f.pc!=pc || f.taken==taken) continue;
                        U d=i-k, j=k-jmin;
                        if (f.raw==raw) {
                            assert(f.encoded!=h);
                            if (j>=30) assert(d%p==0);
                            if (k<start) {warmTwin=true; continue;}
                            twin=true;
                            nearest=d;
                            intact |= j>=30;
                            lastp |= d==p;
                            last12 |= d==12;
                            near |= d<=12;
                        }
                        if (k<start || f.encoded==h) continue;
                        wire6 |= fold(f.encoded,6)==fold(h,6);
                        mix5 |= fold(f.encoded,5)==fold(h,5);
                        if (fold(f.encoded)!=fold(h)) continue;
                        clash=true;
                        if (d%p) continue;
                        aligned=true;
                        if (j<22 && (f.encoded^raw)==(1u<<j)) {
                            assert((candidates(n)>>j)&1);
                            special|=1u<<j;
                        }
                    }
                    const auto &last=events[jmin-1];
                    stationary=(jmin-1>n && jmin-1-n>=start && last.pc==pc && last.raw==raw &&
                                last.length==n && last.taken==taken && (n+1)%p==0);
                    bool strict=stationary && (samePC || splitPC);
                    if (strict) for (U k=jmin; k<i; ++k)
                        strict &= events[k].pc==events[k-n-1].pc;
                    assert((special&anywhere)==special);
                    if (strict && (p==1 || splitPC)) assert(!wire6 && !mix5);
                    out<<group<<','<<name<<','<<pc<<','<<p<<','<<n<<','<<twin<<','<<intact<<','<<lastp<<','
                       <<last12<<','<<near<<','<<stationary<<','<<samePC<<','<<splitPC<<','
                       <<strict<<','<<warmTwin<<','<<clash<<','<<aligned<<','<<wire6<<','
                       <<mix5<<','<<special<<','<<anywhere<<','<<a<<','<<b<<','<<c<<','<<d;
                    if (group=="new") out<<','<<i<<','<<nearest<<','<<raw<<','<<h<<','
                                         <<(nearest?events[i-nearest].encoded:0);
                    else out<<",0,0,0,0,0";
                    out<<'\n';
                }
            }
            seen.insert(key(pc,h,taken));
        }
        raw_model.train(pc,raw,taken);
        p12_model.train(pc,h,taken);
        wire_model.train(pc,h,taken);
        mix_model.train(pc,h,taken);
        h_check=check.next(h_check,taken);
        events.push_back({pc,raw,h,n,bool(taken)});
        n=stop ? 12 : n+1;
        raw=((raw<<1)|taken)&W;
    }
    assert(in.eof() && !in.gcount() && events.size()>start);
    std::cout<<group<<','<<name<<','<<start<<','<<events.size()-start<<','<<breaks<<','
             <<long_breaks<<','<<raw_bad<<','<<p12_bad<<','<<wire_bad<<','<<mix_bad;
    for (U k:{0,1,2,6,5}) std::cout<<','<<optimum(events,start,k);
    std::cout<<'\n';
}

int main(int argc,char **argv) {
    assert(argc>=3);
    std::ofstream out(argv[1]);
    out<<"group,input,pc,p,n,twin,intact,lag_p,lag_12,last12,stationary,single_pc,split_pc,strict,"
          "warm_twin,fold,aligned,wire6,mix5,special_mask,any_mask,raw_miss,p12_miss,wire6_miss,mix5_miss,"
          "ordinal,lag,raw_word,p12_word,earlier_word\n";
    std::cout<<"group,input,warm,measured,break30plus,beyond157,raw,p12,wire6,mix5,"
               "best_raw,best_p12,best_fold,best_wire6,best_mix5\n";
    for(int a=2; a<argc; ++a) {
        std::string path(argv[a]);
        auto pos=path.find('=');
        auto group=path.substr(0,pos);
        scan(group,path.substr(pos+1),group=="x86"?500000:0,out);
    }
    assert(out);
}
