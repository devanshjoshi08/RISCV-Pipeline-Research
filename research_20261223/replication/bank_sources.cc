// How many apparent L1 bank losses could the queue or a tag miss absorb?
// Frozen groups from memory/v2events. Tag access and SQ search still performed.
// First fit and test on the exact frozen baseline. Alternate cases test cost bounds.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <vector>
#include <deque>
#include <string>
using namespace std;
using U=uint64_t;
struct Event{unsigned n,ready,retire,data,size,wr;U ea,pc;};
static_assert(sizeof(Event)==40);
struct Pending{int t,index;bool value;};
struct Req{U pc,line;int mask,set;bool roi,full,ready,merge,miss,likely;};
struct Order{
    long v[4][3]{};
    long raw=0;
    int lost(array<Req,3>a,int n,int rule,int sortpred){
        if(sortpred==1)stable_sort(a.begin(),a.begin()+n,[](auto&x,auto&y){return x.likely<y.likely;});
        int set[8]{},fan[8]{};int loss=0;
        for(int j=0;j<n;j++){
            auto &l=a[j];
            bool bypass=rule==0?l.full:rule==1?l.ready:rule==2?l.merge:l.full||l.miss;
            if(sortpred==2&&bypass)continue;
            bool conflict=false;
            for(int k=0;k<8;k++)if(l.mask&(1<<k))conflict|=fan[k]>=2||(set[k]&&set[k]!=l.set+1);
            if(conflict){
                if(l.roi)loss+=sortpred==-1||!bypass;
            }else for(int k=0;k<8;k++)if(l.mask&(1<<k))set[k]=l.set+1,fan[k]++;
        }
        return loss;
    }
    void add(array<Req,3> a,int n,const string&layout){
        if(n<2)return;
        for(int j=0;j<n;j++){
            auto&r=a[j];int sel=layout[r.set]-'0',m=0;
            for(int w=0;w<8;w++)if(r.mask&(1<<w))m|=1<<(sel^w);
            r.mask=m;
        }
        int base=lost(a,n,0,-1);raw+=base;
        for(int i=0;i<4;i++)for(int s=0;s<3;s++)v[i][s]+=lost(a,n,i,s);
    }
    void output(string group,string name,string layout,long loads,long sim,long full,long data,long merge,long tm){
        cout<<group<<','<<name<<','<<layout<<','<<loads<<','<<sim<<','<<full<<','<<data<<','<<merge<<','<<tm<<','<<raw;
        for(auto&x:v)for(int j=0;j<3;j++)cout<<','<<x[j];
        cout<<'\n';
    }
};
int main(int argc,char**argv){
    assert(argc==5);vector<Event>ev,st(1);
    Event e;
    while(fread(&e,1,sizeof(e),stdin)==sizeof(e)){
        ev.push_back(e);
        if(e.wr)st.push_back(e);
    }
    sort(st.begin(),st.end(),[](auto&a,auto&b){return a.n<b.n;});
    string layout[]={string(64,'0'),argv[3],argv[4]};
    for(auto &s:layout)assert(s.size()==64&&s.find_first_not_of("01234567")==string::npos);
    for(size_t i=1;i<st.size();i++)assert(st[i-1].n<st[i].n&&st[i-1].retire<=st[i].retire);
    Order scores[3];array<Req,3>a{};int n=0;unsigned tick=0;
    long loads=0,sim=0,full=0,data=0,merge=0,tm=0;
    auto flush=[&](){for(int j=0;j<3;j++)scores[j].add(a,n,layout[j]);n=0;};
    int ctr[1024]{};deque<Pending>q;
    auto bit=[](unsigned w){assert(w<=16);return (1u<<w)-1;};
    for(auto &l:ev){
        if(l.wr)continue;
        bool roi=l.n>400000;
        loads+=roi;
        if(l.size>16||l.ea/64!=(l.ea+l.size-1)/64)continue;
        sim+=roi;
        if(tick!=l.ready)flush(),tick=l.ready;
        while(!q.empty()&&q.front().t<=int(tick)){
            auto z=q.front();q.pop_front();
            ctr[z.index]=clamp(ctr[z.index]+(z.value?1:-1),-3,3);
        }
        auto old=lower_bound(st.begin(),st.end(),l.n,[](auto&s,unsigned x){return s.n<x;});
        int cnt=0;unsigned pending=bit(l.size),available=0;bool one=false;
        while(old>st.begin()+1&&pending){
            --old;
            if(old->retire<tick)break;
            if(old->ready>tick||l.ea>=old->ea+old->size||old->ea>=l.ea+l.size)continue;
            auto lo=max(old->ea,l.ea)-l.ea,hi=min(old->ea+old->size,l.ea+l.size)-l.ea;
            unsigned hit=(bit(hi)^bit(lo))&pending;
            if(!hit)continue;
            ++cnt;pending^=hit;available=max(available,old->data);
        }
        one=!pending&&cnt==1;
        bool ready=one&&available<=tick;
        // Only a diagnostic proxy. qsample has no fill merging, and a partial
        // forwarding wait can also extend a load beyond the L1 hit interval.
        bool long_load=cnt==0&&l.data>=tick+13;
        int index=(l.pc^(l.pc>>10))&1023;
        if(roi){full+=one;data+=ready;merge+=!pending;tm+=long_load;}
        int mask=0;
        for(unsigned j=0;j<l.size;j++)mask|=1<<(((l.ea+j)/8)%8);
        assert(n<3);
        a[n++]={l.pc,l.ea/64,mask,int(l.ea/64%64),roi,one,ready,!pending,long_load,ctr[index]>0};
        q.push_back({int(tick)+4,index,one});
    }
    flush();
    for(int j=0;j<3;j++)scores[j].output(argv[1],argv[2],j==0?"mod":j==1?"linear":"skew",loads,sim,full,data,merge,tm);
}
