// Static code comparison, without branch outcomes, targets, operand values or addresses of data.
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include "trace_reader.h"

using Code = std::map<uint64_t,std::string>;

static void collect(Code &code, const char *name) {
    TraceReader r(name);
    size_t n = 0;
    while (r.readInstr()) {
        auto &i=r.mInstr;
        if (!r.dpressed_input->good() || i.mNumInRegs!=i.mInRegs.size() ||
            i.mNumOutRegs!=i.mOutRegs.size()) throw std::runtime_error("bad input");
        std::string sig;
        sig.push_back(char(i.mType));
        sig.push_back(char(i.mNumInRegs));
        for (auto x:i.mInRegs) sig.push_back(char(x));
        sig.push_back(char(i.mNumOutRegs));
        for (auto x:i.mOutRegs) sig.push_back(char(x));
        auto [it,added]=code.emplace(i.mPc,sig);
        if (!added && it->second!=sig) it->second.clear(); // ambiguous PC
        ++n;
    }
    if (n!=2400000) throw std::runtime_error("wrong instruction count");
}

// Keep every overlapping 24-instruction run at aligned consecutive addresses.
static Code spans(const Code &src) {
    Code out;
    for (auto a=src.begin();a!=src.end();++a) {
        auto it=a;
        std::string key;
        for (int j=0;j<24;++j,++it) {
            if (it==src.end() || it->second.empty() || it->first!=a->first+4*j) break;
            key+=it->second;
            if (j==23) out.emplace(a->first,key);
        }
    }
    return out;
}

int main(int argc, char **argv) {
    if (argc!=4) return 1;
    Code prior,fresh;
    collect(prior,argv[1]);
    collect(prior,argv[2]);
    collect(fresh,argv[3]);
    size_t ambiguous=0,commonPc=0,sameSig=0,exact=0,any=0;
    for (auto &[pc,s]:fresh) {
        ambiguous+=s.empty();
        auto it=prior.find(pc);
        if (it!=prior.end()) {
            ++commonPc;
            sameSig+=!s.empty() && s==it->second;
        }
    }
    Code oldRuns=spans(prior),newRuns=spans(fresh);
    std::set<std::string> oldKeys;
    std::set<uint64_t> covered;
    for (auto &[start,s]:oldRuns) oldKeys.insert(s);
    for (auto &[start,s]:newRuns) {
        if (oldKeys.count(s)) {
            ++any;
            for (int i=0;i<24;++i) covered.insert(start+4*i);
            auto it=oldRuns.find(start);
            exact+=it!=oldRuns.end() && it->second==s;
        }
    }
    std::cout<<"OVERLAP "<<prior.size()<<' '<<fresh.size()<<' '<<ambiguous<<' '<<commonPc<<' '
             <<sameSig<<' '<<oldRuns.size()<<' '<<newRuns.size()<<' '<<exact<<' '<<any<<' '
             <<covered.size()<<'\n';
}
