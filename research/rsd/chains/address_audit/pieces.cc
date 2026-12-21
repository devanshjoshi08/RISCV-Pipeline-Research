// Independent parser of ../frontier/build.py's 7 native uint64_t words.
// The ordinal is the vector index, independent of the issue order.
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <map>
#include <unordered_map>
#include <vector>
using U = uint64_t;
struct Obs { U bytes, ready; };
int main(){
    std::unordered_map<U,std::vector<Obs>> hist;
    std::map<unsigned,U> census;
    U a[7], complete=0, pieces=0;
    while (fread(a,sizeof a,1,stdin)==1) {
        ++pieces;
        bool end=(a[1]>>48)&1;
        if ((a[1]>>49)&1) {
            auto& h=hist[a[0]];
            const U n=h.size(), addr=a[2], fetch=a[4]>>32, available=1ULL+uint32_t(a[5]);
            if (complete>=400000) {
                U k=n;
                while (k && h[k-1].ready>=fetch) --k;
                unsigned flags=0;
                if (!end || ((a[1]>>40)&255)) flags|=1; // multi-piece
                if (complete==400000 && !end) flags|=2; // warm boundary
                if (n && h.back().ready==fetch) flags|=4;
                if (k) {
                    const U j=k-1, prev=h[j].bytes;
                    flags|=8;
                    if (prev/64==addr/64) flags|=16;
                    if (n-j>1) flags|=32; // at least one intervening unavailable
                    if (j && h[j-1].ready<fetch) {
                        U stride=prev-h[j-1].bytes;
                        U predicted=prev+stride*(n-j);
                        flags|=64;
                        if (predicted/64==addr/64) flags|=128;
                        if (predicted/64==prev/64) flags|=256;
                        if (j>1 && h[j-2].ready<fetch &&
                            h[j-1].bytes-h[j-2].bytes==stride) flags|=512;
                    } else if (j) flags|=1024; // immediate predecessor unavailable
                }
                ++census[flags];
            }
            h.push_back({addr,available});
        }
        complete+=end;
    }
    assert(feof(stdin) && !ferror(stdin) && complete==2400000);
    printf("%llu\n",(unsigned long long)pieces);
    for (auto x:census) printf("%u,%llu\n",x.first,(unsigned long long)x.second);
}
