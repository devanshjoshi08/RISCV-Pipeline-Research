// Independent extractor. Each successful changed observation produces one row, annotated with risk flags.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <map>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;
struct Op {
    uint64_t pc;
    uint8_t br,cond;
    array<uint8_t,2> w;
    array<uint8_t,4> r;
    array<uint64_t,2> stores;
    array<uint64_t,4> loads;
    bool same(const Op& o)const {return pc==o.pc&&r==o.r&&w==o.w;}
    bool keepflags()const{return br&&find(w.begin(),w.end(),26)!=w.end()&&find(r.begin(),r.end(),25)!=r.end()
       &&all_of(r.begin(),r.end(),[](auto x){return x==0||x==25||x==26;});}
    bool memless()const{return stores==array<uint64_t,2>{}&&loads==array<uint64_t,4>{};}
    bool probe()const{return stores==array<uint64_t,2>{}&&loads[0]&&!(loads[1]|loads[2]|loads[3]);}
};
static_assert(sizeof(Op)==64);
bool root(int x){return x>=3&&x<=18;}
int sizeclass(int x){
    if(root(x))return 64;
    if(x>=27&&x<=38)return ((x-27)%3==2)?16:8;
    if(x>=39&&x<=42)return 16;
    if(x>=45&&x<=52)return x%2?32:8;
    if(x>=53&&x<=56)return 32;
    if(x>=59&&x<=82)return 8<<((x-59)%3);
    return 0;
}
bool rejectflag(const Op&o,uint64_t branch){
    // Conservative flag-instruction length screen. Protect against SAHF, BT, VERR/VERW.
    auto len=branch-o.pc;
    int width=sizeclass(o.r[0]);
    bool hi=o.r[0]>=28&&o.r[0]<=37&&(o.r[0]-28)%3==0;
    if(len<2||len>15)return true;
    if(o.r[1]&&width!=sizeclass(o.r[1]))return true;
    if(width==8)return !o.r[1]&&hi;
    if(width==16&&!o.r[1]&&len>=3)return true;
    return len>=uint64_t(width==32?3:4);
}
bool clearinput(const Op&o){
    return !(o.br||o.r[2]||o.r[3])&&sizeclass(o.r[0])&&(o.r[1]==0||sizeclass(o.r[1]));
}
struct Link {
    int a,b,level;
};
struct Count{int total=0,first=0,later=0;
    void add(int a,int b){if(total++==0){first=a;later=b;}}
};
struct Model {
    vector<Op> seq;
    vector<array<int,4>> writes;
    array<unordered_map<uint64_t,int>,2> last;
    map<vector<int>,Count> record;
    static constexpr int missing=-1;
    bool gather(vector<int>&items,int r,int begin,int finish){
        if(finish-begin>256)return false;
        for(int i=begin;i<finish;++i)for(int w:seq[i].w){
            assert(w!=r);
            if(!sizeclass(w)||(root(w)&&root(r)))continue;
            items.push_back(256*r+w);
        }
        return true;
    }
    void compare(int which,int i,int position){
        auto &prior=last[which];
        auto site=seq[position].pc;
        auto it=prior.find(site);
        int old=it==prior.end()?missing:it->second;
        prior[site]=i;
        if(old==missing||i-old>128||!seq[i].same(seq[old]))return;
        if(which?seq[old+1].cond==seq[i+1].cond:seq[old].loads[0]==seq[i].loads[0])return;
        int flags=which&&rejectflag(seq[i],site)?2:0;
        int high=0;
        vector<Link> pending{{old,i,0}};
        vector<int> items(3);
        for(unsigned k=0;k<pending.size();++k){
            if(pending.size()>31)return;
            const auto [a,b,d]=pending[k];
            high=max(high,d);
            assert(seq[a].same(seq[b])&&clearinput(seq[b]));
            for(int j=0;j<2&&seq[a].r[j];++j){
                int reg=seq[a].r[j];
                int u=writes[a][j],v=writes[b][j];
                if(u==v){
                    if(!gather(items,reg,a,b))return;
                    continue;
                }
                if(d==4||u<0||v-u>256)return;
                const auto&x=seq[v];
                if(!x.same(seq[u])||!clearinput(x)||!x.memless()||!seq[u].memless())return;
                if(x.w[0]!=reg||!(x.w[1]==0||x.w[1]==25))return;
                if(x.w[1]==25)flags|=1;
                if(!gather(items,reg,u+1,a)||!gather(items,reg,v+1,b))return;
                pending.push_back({u,v,d+1});
            }
        }
        items[0]=which;items[1]=high;items[2]=flags;
        sort(items.begin()+3,items.end());
        items.erase(unique(items.begin()+3,items.end()),items.end());
        record[items].add(old,i);
    }
    void run(int n){
        seq.resize(n);writes.resize(n);
        assert(fread(seq.data(),sizeof(Op),n,stdin)==size_t(n));
        array<int,256> latest;
        latest.fill(missing);
        for(int i=0;i<n;i++){
            const auto&o=seq[i];
            if(clearinput(o)){
                for(int j=0;j<2;j++)writes[i][j]=latest[o.r[j]];
                if(o.probe()) compare(0,i,i);
                if(i+1<n&&o.memless()&&o.w==array<uint8_t,2>{25,0}&&seq[i+1].keepflags())compare(1,i,i+1);
            }
            for(int w:o.w)if(w)latest[w]=i;
        }
        for(const auto& [k,v]:record){
            cout<<k[0]<<','<<k[1]<<','<<k[2]<<','<<v.total<<','<<v.first<<','<<v.later<<',';
            for(size_t j=3;j<k.size();j++)cout<<(k[j]>>8)<<'.'<<(k[j]&255)<<' ';
            cout<<'\n';
        }
    }
};
int main(int argc,char**argv){assert(argc==2);Model model;model.run(atoi(argv[1]));}
