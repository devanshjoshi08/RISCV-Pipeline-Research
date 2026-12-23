#pragma once
#include "v2.hh"
#include <algorithm>
#include <array>
#include <deque>
#include <iostream>
#include <unordered_map>
#include <string>
#include <vector>
#include <limits>
using namespace v2;
using namespace std;
constexpr int span=64;
static Word mix(Word v){
    v=(v^(v>>30))*0xbf58476d1ce4e5b9ULL;
    v=(v^(v>>27))*0x94d049bb133111ebULL;
    return v^(v>>31);
}
static bool within(Word val){return val<=4096||val>=Word(-4096);}
static bool fits(int k,Word x){return k==8||(x>>(k*8))==0;}
struct Run{
    Word val=0;
    int count=0;
    void update(Word n){
        if(count&&n==val)count=min(255,count+1);
        else{val=n;count=1;}
    }
};
struct Local{
    Run last,step,avd;
    int inflight=0;
    void observe(Word val,Word ea){
        if(last.count)step.update(val-last.val);
        last.update(val);
        avd.update(val-ea);
        --inflight;assert(inflight>=0);
    }
};
struct Event{
    Word key=0,ea=0,val=0;
    int when=0;
    int id=0,size=0;
    bool stack=false,branch=false;
};
struct Choice{
    const Event* from=nullptr;
    Word prediction=0,delta=0;
    int conf=0,pos=0;
    void offer(const Event&e,const Run&r,int idx,bool restrict=true){
        if(r.count<=conf||(restrict&&!within(r.val)))return;
        conf=r.count;prediction=e.val+r.val;delta=r.val;from=&e;pos=idx;
    }
};
struct Count{
    long long hit=0,bad=0;
    void add(bool good){good?++hit:++bad;}
};
static bool is_stack(const Raw&r){
    return find(r.bytes+12,r.bytes+16,6)!=r.bytes+16;
}
static bool eligible(const Raw&r){
    int width=r.size(0);
    return !r.bytes[8]&&r.address(0)&&!r.address(1)&&!r.address(4)&&!r.address(5)
       &&(width==1||width==2||width==4||width==8)&&!r.bytes[119]
       &&r.bytes[10]&&r.bytes[10]!=25&&r.bytes[10]!=26&&!r.bytes[11];
}
static void choose(Run&best,Word v,int confidence){
    if(confidence>best.count){best.count=confidence;best.val=v;}
}
