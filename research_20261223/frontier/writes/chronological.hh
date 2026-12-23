#pragma once
#include "dyad.hh"
#include "fragments.hh"
#include <set>
#include <queue>
#include <vector>
#include <string>
namespace dyad {
// Select a pair when the second operand arrives, not by static age order.
// External records are traversed in order. Future records rename monotonically
// after all decisions that were necessary to release a capacity token.
struct Chronological{
    using Job=std::pair<int,int>;
    std::priority_queue<Job,std::vector<Job>,std::greater<Job>>jobs;
    std::multiset<int>tokens;
    std::vector<unsigned char>joined;
    const std::vector<int>&release;
    int cap,delay,age,used=-1,seen=-1,collision=0,paired=0,advanced=0,attempt=0;
    std::string mode;
    struct Segment{int lo,hi,busy,done,expires;u64 mask;};
    int depth=0,retry=0,appended=0;
    bool validate=false;
    std::vector<Segment>parts;
    Chronological(const std::vector<int>&rel,int capacity,int latency,int ages,std::string action,int pieces=0,int wait=0):
        joined(action.empty()?0:rel.size()),release(rel),cap(capacity),delay(latency),age(ages),mode(action),
        depth(pieces),retry(wait),validate(bool(getenv("VERIFY_PACK"))),parts(pieces&&!action.empty()?rel.size():0){}
    int warm=0;
    void segments(int b,int ready){
        auto left=parts[b-1],right=parts[b];
        int lo=left.lo,hi=right.hi;
        assert(left.hi==b-1&&right.lo==b);
        if(hi-lo+1>depth||release[lo]<=ready)return;
        if(mode=="fresh"&&!(lo==b-1&&left.done==ready)&&!(hi==b&&right.done==ready))return;
        if(mode=="append"&&hi!=b&&lo!=b-1)return;
        u64 mask=0;
        bool up=true,down=true;
        Parts data{};
        for(int i=lo;i<=hi;++i){
            u64 a=parts[i].mask;
            if(mask&a)return;
            if(i>lo){
                up&=parts[i-1].mask<a;
                down&=parts[i-1].mask>a;
            }
            data[i-lo]=a;mask|=a;
        }
        if(mode=="ordered"&&!up&&!down)return;
        if(used==ready||left.busy>ready||right.busy>ready){
            if(ready<parts[b].expires)jobs.push({ready+1,b});
            else collision+=b>warm;
            return;
        }
        if(validate)assert(unpack(mask,encode(data,hi-lo+1))==data);
        used=ready;paired+=b>warm;appended+=b>warm&&hi-lo>=2;
        int early=ready+delay;
        if(early<release[b-1]){
            auto it=tokens.find(release[b-1]);assert(it!=tokens.end());
            tokens.erase(it);tokens.insert(early);advanced+=b>warm;
        }
        for(int i=lo;i<=hi;++i){parts[i].lo=lo;parts[i].hi=hi;parts[i].busy=early;}
    }
    void execute(){
        auto[ready,b]=jobs.top();jobs.pop();
        int a=b-1;
        assert(ready>=seen);seen=ready;
        if(depth){segments(b,ready);return;}
        if(joined[a]||joined[b]||release[a]<=ready)return;
        if(used==ready){collision+=b>warm;return;}
        used=ready;joined[a]=joined[b]=1;paired+=b>warm;
        int early=ready+delay;
        if(early<release[a]){
            auto it=tokens.find(release[a]);assert(it!=tokens.end());
            tokens.erase(it);tokens.insert(early);advanced+=b>warm;
        }
    }
    int barrier(int q,int earliest){
        int bound=q>age?release[q-age]+1:0;
        earliest=std::max(bound,earliest);
        while(!jobs.empty()&&(jobs.top().first<=earliest||
             (int(tokens.size())>=cap&&jobs.top().first<=*tokens.begin())))execute();
        if(int(tokens.size())>=cap){
            bound=std::max(bound,*tokens.begin()+1);
            tokens.erase(tokens.begin());
        }
        assert(seen<=std::max(earliest,bound));
        return bound;
    }
    template<class S>void add(int q,const S&x,const S&y,int shift,int da,int db,int rb,int drain,bool simple,bool scored){
        tokens.insert(drain);
        if(!scored)warm=q;
        int width=1<<shift;
        if(depth){
            u64 a=y.bytes<=width&&natural(y.addr,y.bytes)?span(y.addr&(width-1),y.bytes):0;
            parts[q]={q,q,0,db,0,a};
        }
        if(!simple||q==1||mode=="check")return;
        if(!natural(x.addr,x.bytes)||!natural(y.addr,y.bytes))return;
        if(x.bytes>width||y.bytes>width||(x.addr>>shift)!=(y.addr>>shift))return;
        int a=x.addr&(width-1),b=y.addr&(width-1);
        if(a+x.bytes>b&&b+y.bytes>a)return;
        assert(accepts(span(a,x.bytes),span(b,y.bytes)));
        if(mode=="opposite"&&(a<width/2)==(b<width/2))return;
        if(mode=="even"&&(q&1))return;
        if(mode=="single"&&da==db)return;
        if(mode=="equal8"&&(x.bytes!=8||y.bytes!=8))return;
        int ready=mode=="post"?rb:std::max(da,db);
        if(depth)parts[q].expires=ready+retry;
        assert(ready>seen);attempt+=scored;jobs.push({ready,q});
    }
    void finish(){while(!jobs.empty())execute();}
};
}
