// No table of actual GPR parent names. Reads only integer ranges and effects.
#include <vector>
#include <array>
#include <set>
#include <map>
#include <unordered_map>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <string>
#include <iostream>
using namespace std;
using U=uint64_t;
using B=uint8_t;
struct Inst { U pc;B br,take,d[2],s[4];U wr[2],rd[4];};
static_assert(sizeof(Inst)==64);
bool full(int x){return x>=3&&x<=18;}
bool reg(int x){return full(x)||(x>=27&&x<=42)||(x>=45&&x<=56)||(x>=59&&x<=82);}
bool simple(Inst r){
   return reg(r.s[0])&&(!r.s[1]||reg(r.s[1]))&&!r.s[2]&&!r.s[3]&&!r.br;
}
bool mem(const Inst&r){return r.wr[0]||r.rd[0]||r.wr[1]||r.rd[1]||r.rd[2]||r.rd[3];}
bool same(const Inst&x,const Inst&y){return x.pc==y.pc&&!memcmp(x.s,y.s,4)&&!memcmp(x.d,y.d,2);}
struct Obs {int n=-1;U label=0;};
struct Result {int count=0;U pc=0;int first=0,second=0;};
using Tags=vector<unsigned short>;
struct Screen {
 vector<Inst> v;
 vector<array<int,4>> before;
 map<pair<int,Tags>,Result> occurs;
 unordered_map<U,Obs> seen[2];
 int equal_pc[2]{},changed[2]{},derived[2][6]{};
 int cap=4;
 Tags cols;
 bool add(int lo,int hi,int src){
    if(hi-lo>256)return false;
    for(int n=lo;n<hi;n++)for(int z:v[n].d){
        if(!reg(z))continue;
        assert(z!=src);
        if(!full(z)||!full(src))cols.push_back((src<<8)|z);
    }
    return true;
 }
 // If these two reads have different values then some column in cols must hold.
 // When distinct raw writers exist compare deterministic producers recursively,
 // accounting for unnamed writes to the read unit after each producer.
 bool follow(int l,int r,int dep,int&deep,int&budget){
    if(--budget<0||dep>cap)return false;
    deep=max(deep,dep);assert(l<r&&same(v[l],v[r]));
    for(int i=0;i<4;i++){
       int src=v[l].s[i];if(!src)continue;
       if(!reg(src))return false;
       int a=before[l][i],b=before[r][i];
       if(a==b){
          if(!add(l,r,src))return false;
       }else{
          assert(a<b&&b>=l&&b<r);
          if(a<0||b-a>256||dep==cap||!same(v[a],v[b]))return false;
          auto&x=v[a];auto&y=v[b];
          if(mem(x)||mem(y)||!simple(x)||!simple(y)||x.d[0]!=src||(x.d[1]&&x.d[1]!=25))return false;
          if(!add(a+1,l,src)||!add(b+1,r,src)||!follow(a,b,dep+1,deep,budget))return false;
       }
    }
    return true;
 }
 void observe(int type,U site,int n,U label){
    auto&prev=seen[type][site];
    if(prev.n>=0&&n-prev.n<=128&&same(v[prev.n],v[n])){
        equal_pc[type]++;
        if(prev.label!=label){
            changed[type]++;
            int depth=0,budget=31;cols.clear();
            if(follow(prev.n,n,0,depth,budget)){
                derived[type][depth]++;
                sort(cols.begin(),cols.end());cols.erase(unique(cols.begin(),cols.end()),cols.end());
                auto& z=occurs[{10*type+depth,cols}];
                if(!z.count){z.first=prev.n;z.second=n;z.pc=site;}
                z.count++;
            }
        }
    }
    prev={n,label};
 }
 void run(int total){
    array<int,256> last;last.fill(-1);
    before.resize(total);v.resize(total);
    assert(fread(v.data(),sizeof(Inst),total,stdin)==size_t(total));
    for(int n=0;n<total;n++){
        auto&x=v[n];assert(x.pc&&x.br<2&&x.take<2);
        for(int j=0;j<4;j++)before[n][j]=last[x.s[j]];
        if(simple(x)&&x.rd[0]&&!x.rd[1]&&!x.rd[2]&&!x.rd[3]&&!x.wr[0]&&!x.wr[1])
             observe(0,x.pc,n,x.rd[0]);
        if(n&&x.br&&(x.d[0]==26||x.d[1]==26)){
            bool reads=false,clean=true;
            for(int s:x.s){reads|=s==25;clean&=!s||s==25||s==26;}
            auto&z=v[n-1];
            if(clean&&reads&&simple(z)&&!mem(z)&&z.d[0]==25&&!z.d[1])observe(1,x.pc,n-1,x.take);
        }
        for(int d:x.d)if(d)last[d]=n;
    }
    for(int k:{0,1}){
       cerr<<equal_pc[k]<<','<<changed[k];
       for(int i=0;i<=cap;i++)cerr<<','<<derived[k][i];
       cerr<<(k?'\n':',');
    }
    for(auto&[key,z]:occurs){
       auto&[k,s]=key;
       cout<<k/10<<','<<k%10<<','<<z.count<<','<<z.first<<','<<z.second<<','<<z.pc<<',';
       for(auto a:s)cout<<(a>>8)<<'.'<<(a&255)<<' ';
       cout<<'\n';
    }
 }
};
int main(int argc,char**argv){
    assert(argc==2);Screen t;t.run(stoi(argv[1]));
}
