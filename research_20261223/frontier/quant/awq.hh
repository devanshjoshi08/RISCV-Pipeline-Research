#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <queue>
#include <tuple>
#include <vector>
using namespace std;
vector<uint8_t> loadbytes(const string& key, size_t n){
    ifstream f("cache/"+key,ios::binary);assert(f);
    vector<uint8_t> y(n);f.read((char*)y.data(),n);assert(f&&f.peek()==EOF);return y;
}
struct Row { int z,s; array<uint8_t,128> w; };
vector<Row> loadrows(const string& key,int ng,int nout) {
    int n=ng*nout;assert(n%8==0);
    auto w=loadbytes(key+".qweight",64*n), z=loadbytes(key+".qzeros",n/2),s=loadbytes(key+".scales",2*n);
    vector<Row> rows(n);
    constexpr int reorder[]={0,4,1,5,2,6,3,7}; // AWQ_REVERSE_ORDER
    for(int i=0;i<n;i++) {
        int ix=(i&~7)+reorder[i&7], shift=(ix&1)*4;
        auto& r=rows[i];
        r.z=(z[ix/2]>>shift)&15;
        r.s=s[2*i]+s[2*i+1]*256;
        int off=ix/nout*128*nout+ix%nout;
        for(int k=0;k<128;k++) r.w[k]=(w[(off+k*nout)/2]>>shift)&15;
    }
    return rows;
}
using H=array<long,16>;
long count(const H& h){return accumulate(h.begin(),h.end(),0L);}
double bits(const H& h) {double n=count(h),b=0;for(double q:h) if(q>0) b+=q*log2(n/q); return b;}
long huffman(const H& h) {
    priority_queue<long,vector<long>,greater<long>> heap;
    for(long q:h) if(q>0)heap.push(q);
    long c=0;while(heap.size()>1){long a=heap.top();heap.pop();long b=a+heap.top();heap.pop();heap.push(b);c+=b;}
    return c;
}
