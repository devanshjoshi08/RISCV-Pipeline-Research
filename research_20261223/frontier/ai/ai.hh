#pragma once
#include <zlib.h>
#include <array>
#include <cstdint>
#include <string>
#include <cassert>
#include <stdexcept>
#include <algorithm>
#include <vector>
#include <iostream>
#include <unordered_map>
using namespace std;
using U=uint64_t;
using B=uint8_t;
struct Rec{
    U pc;
    B branch,taken,d[2],s[4];
    U wr[2],rd[4];
};
static_assert(sizeof(Rec)==64);
class Stream{
    gzFile f;
public:
    explicit Stream(const char* path):f(gzopen(path,"rb")){
        if(!f||gzbuffer(f,1<<18))throw runtime_error("gzip file open");
    }
    ~Stream(){gzclose(f);}
    bool read(Rec&r){
        int n=gzread(f,&r,sizeof(r));
        if(n!=sizeof(r))return false;
        assert(r.pc && r.branch<=1 && r.taken<=1);return true;
    }
};
struct Cache{
    struct Line{U tag=~0ULL;int accessed=0;};
    vector<array<Line,8>> sets;
    explicit Cache(int ways8):sets(ways8){}
    bool hit(U addr,int n,bool alloc=true){
        U id=addr>>6;auto&s=sets[id%sets.size()];
        Line* old=&s[0];
        for(auto&l:s){
            if(l.tag==id){l.accessed=n;return true;}
            if(l.accessed<old->accessed)old=&l;
        }
        if(alloc)*old={id,n};
        return false;
    }
};
