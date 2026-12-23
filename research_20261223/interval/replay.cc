// Trace-time queue pressure screen. Keep the ready and retire times fixed.
// Slow byte coverage uses a backward scan. Fast answers validated separately in replication/sq.cc.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <deque>
#include <limits>
using namespace std;
using U=uint64_t;
using Id=unsigned;
struct E{Id id,ready,retire,data,size,wr;U addr,pc;};
static_assert(sizeof(E)==40);
struct Op{E e;Id floor,slot;};
vector<E> st(1);
vector<Op>ops;
struct Q{
    Id free=0,peak=0,len=0,changed=0;long total=0,w8=0,w32=0,svc=0,omit=0;
    deque<pair<Id,Id>> q;
    void offer(Id t,Id upper,Id low,Id width,Id before,bool live){
        while(!q.empty()&&q.front().first<=t)q.pop_front();
        Id wait=free>t?free-t:0,begin=t+wait;
        peak=max(peak,wait);len=max(len,Id(q.size()));
        total+=wait;w8+=wait>=8;w32+=wait>=32;
        Id groups=upper>=low?(upper-1)/width-(low-1)/width+1:1;
        Id cost=groups;
        if(live&&upper>=low){
            Id allowed=before;
            for(auto [tick,lim]:q)if(tick>begin-1)allowed=min(allowed,lim);
            // Every earlier request finishes by the new start, and any younger
            // uop cannot retire before this load. Distinct future arrivals may
            // still constrain the frontier. Use this only as an optimistic bound.
            Id hi=upper;
            for(Id i=0;i<groups;i++){
                Id tick=begin+i;
                if(hi<=allowed&&st[hi].retire<tick){cost=max(1u,i);omit+=groups-i;break;}
                hi=(hi-1)/width*width;
            }
        }
        changed+=cost<groups;svc+=cost;free=begin+cost;q.emplace_back(free,before);
    }
    void header(string k){for(auto s:{"cycles","wait","w8","w32","peak","len","changed","omit"})cout<<','<<k<<'_'<<s;}
    void show(){cout<<','<<svc<<','<<total<<','<<w8<<','<<w32<<','<<peak<<','<<len<<','<<changed<<','<<omit;}
};
struct Config{int bytes,entries,k;bool mix,combine;};
struct Run{
    Config cfg;vector<array<Id,5>>table;
    Q fix8,fix16,reclaim8,reclaim16,simple8;
#define MEASURES(F) F(loads) F(stores) F(reads) F(writes) F(checked) F(tags) F(live) F(nohit) F(direct) F(multi) F(slow) F(partial) F(overflow) F(wide) F(requests) F(uncertain)
#define CREATE(a) long a=0;
    MEASURES(CREATE)
    explicit Run(Config c):cfg(c),table(c.entries){}
    Id idx(U addr)const{
        U x=addr/unsigned(cfg.bytes);
        if(cfg.mix)x^=(addr>>12)*0xd1b54a32d192ed03ull;
        return x&(cfg.entries-1);
    }
    static U ones(Id n){return n==64?~U(0):(U(1)<<n)-1;}
    static U mask(const E&s,U lo,U hi){
        if(s.addr>=hi||s.addr+s.size<=lo)return 0;
        auto first=max(s.addr,lo)-lo,end=min(s.addr+s.size,hi)-lo;
        return ones(end)^ones(first);
    }
    void apply(const Op&o){
        auto &e=o.e;Id f=o.floor,t=o.slot;
        if(e.wr){
            stores+=e.id>400000;
            for(U b=e.addr;b<e.addr+e.size;b=(b/cfg.bytes+1)*cfg.bytes){
                writes+=e.id>400000;Id id=t;
                auto &row=table[idx(b)];
                for(int j=0;j<=cfg.k;j++){
                    if(row[j]==id)break;
                    if(row[j]<id)swap(row[j],id);
                }
            }
            return;
        }
        if(e.id<=400000)return;
        loads++;
        bool bad=false,has=false,p=false,ov=false;
        Id hi=0,lo=t+1;
        int checked_tags=0;
        array<Id,256> unique{};
        int n=0;
        for(U b=e.addr;b<e.addr+e.size;b=(b/cfg.bytes+1)*cfg.bytes){
            auto end=min(e.addr+e.size,(b/cfg.bytes+1)*cfg.bytes);
            ++reads;
            auto &row=table[idx(b)];
            auto d=row[cfg.k];
            U need=ones(end-b),hit=0;
            Id first=0,upper=0;
            bool partialhit=false;
            for(int j=0;j<cfg.k;j++){
                auto id=row[j];
                if(id<=f)break;
                if(id>t)continue;
                ++checked_tags;
                if(find(unique.begin(),unique.begin()+n,id)==unique.begin()+n)unique[n++]=id;
                U bit=mask(st[id],b,end);
                if(bit&~hit){
                    if(!first)first=id;
                    hit|=bit;
                }
            }
            partialhit=first&&mask(st[first],b,end)!=need;
            bool unknown=d>f&&hit!=need;
            bool must=!cfg.combine&&partialhit;
            if(!unknown&&!must){
                checked++;
                has|=hit!=0;
                continue;
            }
            bad=true;ov|=unknown;p|=partialhit;
            upper=must?first:min(d,t);
            if(!upper||upper<=f){uncertain++;continue;}
            U unfilled=must?need:need&~hit;
            Id stop=f+1;
            for(Id w=upper;w>f;--w){
                auto&s=st[w];
                if(s.ready>e.ready)continue;
                unfilled&=~mask(s,b,end);
                if(!unfilled){stop=w;break;}
            }
            lo=min(lo,stop);hi=max(hi,upper);
        }
        tags+=checked_tags;requests+=n;live+=bool(n);
        if(bad){
            slow++;partial+=p;overflow+=ov;wide+=e.size>8;
            fix8.offer(e.ready,hi,lo,8,t,false);
            fix16.offer(e.ready,hi,lo,16,t,false);
            reclaim8.offer(e.ready,hi,lo,8,t,true);
            reclaim16.offer(e.ready,hi,lo,16,t,true);
            simple8.offer(e.ready,t,lo,8,t,false);
        }else{
            nohit+=!has;direct+=has;multi+=has&&n>1;
        }
    }
    void show(string name,bool header=false){
        if(header)cout<<"trace,bytes,entries,k,mix,combine";
        else cout<<name<<','<<cfg.bytes<<','<<cfg.entries<<','<<cfg.k<<','<<cfg.mix<<','<<cfg.combine;
#define EMIT(a) if(header)cout<<"," #a;else cout<<','<<a;
        MEASURES(EMIT)
#define QOUT(a) if(header)a.header(#a);else a.show();
        QOUT(fix8)QOUT(fix16)QOUT(reclaim8)QOUT(reclaim16)QOUT(simple8)
        cout<<'\n';
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    if(string(argv[1])=="header"){Run({8,512,2,0,0}).show("",true);return 0;}
    E e;
    while(fread(&e,1,sizeof e,stdin)==sizeof e){ops.push_back({e,0,0});if(e.wr)st.push_back(e);}
    sort(st.begin(),st.end(),[](auto a,auto b){return a.id<b.id;});
    Id floor=0;int prior=0;
    for(auto &o:ops){
        auto &r=o.e;assert(int(r.ready)>=prior);prior=r.ready;
        while(floor+1<st.size()&&st[floor+1].retire<r.ready)floor++;
        o.floor=floor;
        o.slot=(lower_bound(st.begin(),st.end(),r.id,[](auto x,Id id){return x.id<id;})-st.begin())-1+r.wr;
        assert(o.slot>=o.floor);
    }
    Config configs[]={{8,512,2,0,0},{8,512,2,0,1},{8,512,2,1,0},{8,512,2,1,1},
       {4,512,2,0,0},{4,512,2,1,0},{4,1024,2,0,0},{4,1024,1,0,0},
       {2,512,2,0,0},{2,2048,1,0,0},{2,2048,2,0,0},{1,4096,2,0,0},
       {16,256,2,0,0},{16,256,4,0,1},{8,512,1,0,0},{8,512,3,0,0},{8,512,4,0,1}};
    for(auto c:configs){
        Run x(c);for(auto&o:ops)x.apply(o);x.show(argv[1]);
    }
}
