#pragma once
#include "trace.hh"
#include <climits>
#include <cmath>
#include <unordered_map>
struct Event {
    U pc;
    I line;
    int tic,part,next=INT_MAX;
    bool wr;
    int sub=0;bool first=true;
};
inline std::vector<Event> split(const Replay&r,int kind){
    std::vector<Event> res;res.reserve(r.events.size()*2);
    for(const auto&e:r.events){
        int step=kind==2||kind==3?16:e.bytes;
        for(int pos=0;pos<e.bytes;pos+=step){
            U a=e.addr+pos;
            U pc=e.pc;
            if(kind==3)pc^=U(pos/16)<<9;
            if(kind==4)a=uint32_t(a);
            int count=kind==1?1:std::min(step,e.bytes-pos);
            for(U line=a>>6;line<=((a+count-1)>>6);line++)
                res.push_back({pc,I(line),e.n,Replay::part(e.addr),INT_MAX,e.write,int(a&63),line==(a>>6)});
        }
    }
    return res;
}
inline void prepare(std::vector<Event>&e){
    std::unordered_map<I,int> upcoming;
    for(int j=e.size()-1;j>=0;j--){
        auto it=upcoming.try_emplace(e[j].line,j);
        if(!it.second){e[j].next=it.first->second;it.first->second=j;}
    }
}
// Independent implementation of the rules from frontier/ai/rings.cpp.
// Detector state advances once per touched cache line, indexed by architectural instruction time.
struct Cycle {
    I origin=0,cursor=0,length=0;
    int stamp=0,version=0;
    bool valid(int t)const{return length!=0&&t-stamp<=256;}
    void replace(I x,I l,int t){origin=cursor=x;length=l;stamp=t;version=(version+1)%8;}
};
struct Monitor{
    int sig=-1;
    I line=0,delta=0;
    int equal=0;
};
struct Tracker {
    std::array<Monitor,64> histories{};
    std::array<Cycle,4> cycles{};
    int changes=0;
    int active(int t)const{
        int a=0;for(auto &r:cycles)a+=r.valid(t);return a;
    }
    int take(const Event&e,bool aware=false){
        if(e.wr)return -1;
        const U p=e.pc;const I x=e.line;const int t=e.tic;
        auto &h=histories[(p^(p>>6)^(p>>12))%64];
        I unit=aware?64:1;
        I sample=aware?x*unit+e.sub:x;
        bool parse=!aware||e.first;
        bool same=parse&&h.sig==int(p%4096);I step=sample-h.line;
        if(same&&h.equal>=6&&h.delta>0&&h.delta<=4*unit&&step<=-1&&step>=-16384*unit&&h.delta-step>=16*unit){
            const I size=(h.delta-step+unit-1)/unit;
            auto found=std::find_if(cycles.begin(),cycles.end(),[&](const Cycle&r){
                return r.valid(t)&&r.length==size&&std::abs(x-r.origin)<=4;
            });
            if(found==cycles.end()){
                found=std::min_element(cycles.begin(),cycles.end(),[](const Cycle&a,const Cycle&b){return a.stamp<b.stamp;});
                found->replace(x,size,t);changes++;
            }else{found->cursor=x;found->stamp=t;}
        }
        if(parse)h={int(p%4096),sample,step,same&&step==h.delta?std::min(7,h.equal+1):1};
        int id=-1;I best=6,dist=0;
        for(int k=0;k<4;k++){
            const auto &r=cycles[k];
            if(!r.valid(t)||x+4<r.origin||x>r.origin+r.length+8)continue;
            I rel=x-r.cursor;if(rel<(-r.length)/2)rel+=r.length;
            if(std::abs(rel)<best){id=k;best=std::abs(rel);dist=rel;}
        }
        if(id<0)return id;
        auto &c=cycles[id];
        if(x>=c.origin+c.length+4){c.replace(c.origin+c.length,c.length,t);changes++;}
        if(c.cursor<=x||dist>0)c.cursor=x;
        c.stamp=t;return id;
    }
};
enum Policy {LRU,MRU,RING,RING_LRU,RING_ONE,BIASA,BIASW,GUARD_LIFO,OPT,TOTAL};
constexpr const char* modes[]={"lru","mru16","stream16","streamlru","single16","evict_a","evict_w","lifo16","opt"};
struct Entry{I key=-1;int stamp=0,channel=-1,epoch=0,part=-1,next=0,insert=0;bool dirty=false;};
struct Counters{
    U read=0,write=0,dirty=0,special=0,total=0,owned=0,dual=0;
    U per[5]{};
};
class Sim {
    std::vector<std::array<Entry,8>> sets;
    int pol;
public:
    Counters s;
    Sim(int kb,int p):sets(kb*2),pol(p){}
    I priority(const Entry&l,const Event&e,const Tracker&d,bool special)const{
        constexpr I BIG=1LL<<36;
        if(l.key<0)return 1LL<<58;
        if(!special||pol==LRU)return -l.stamp;
        if(pol==OPT)return l.next;
        I age=e.tic-l.stamp;
        if(age<=16)return age-BIG;
        if(pol==MRU)return -age;
        if(pol==GUARD_LIFO)return I(l.insert);
        if(pol==BIASA||pol==BIASW){
            if(l.part==(pol==BIASA?0:1))return BIG+age;
            return age;
        }
        const auto k=l.channel;
        if(k<0||!d.cycles[k].valid(e.tic)||l.epoch!=d.cycles[k].version)return BIG+age;
        I len=d.cycles[k].length;
        return len*(1LL<<20)+(pol==RING_LRU?age:-age);
    }
    void read(const Event&e,const Tracker&d,int channel,int active,bool roi){
        auto&way=sets[e.line%sets.size()];
        bool special=true;
        if(pol==LRU)special=false;
        if(pol==RING||pol==RING_LRU)special=active>=2;
        if(pol==RING_ONE)special=active>=1;
        if(roi){s.total++;s.owned+=channel>=0;s.dual+=active>=2;}
        for(auto &l:way)if(l.key==e.line){
            l.stamp=e.tic;l.next=e.next;l.dirty|=e.wr;
            if(channel>=0){l.channel=channel;l.epoch=d.cycles[channel].version;}
            return;
        }
        Entry *old=nullptr;I highest=LLONG_MIN;
        for(auto &l:way){
            I pri=priority(l,e,d,special);
            if(pri>highest){highest=pri;old=&l;}
        }
        if(roi){
            s.read+=!e.wr;s.write+=e.wr;s.dirty+=old->dirty;
            s.per[e.part]++;s.special+=special;
        }
        *old={e.line,e.tic,channel,channel<0?0:d.cycles[channel].version,e.part,e.next,e.tic,e.wr};
    }
};
static void header(){
    std::cout<<"case,m,n,k,mr,nr,nc,order,woff,aoff,coff,split,inst,warm,refs,owned,dual,changes,kb,policy,read,write,dirty,special,ma,mw,mc,ms,mp\n";
}
class Deadline {
    struct Rec{int t;U key;};
    struct Way{I tag=-1;int deadline=0;bool dirty=false;};
    std::unordered_map<I,Rec> ghost;
    std::unordered_map<U,int> periods;
    std::vector<std::array<Way,8>> bank;
    bool bypass,offset;
public:
    Counters s;
    Deadline(int kb,bool b,bool o):bank(kb*2),bypass(b),offset(o){}
    void read(const Event&e,bool roi){
        auto &set=bank[e.line%bank.size()];
        Way *victim=nullptr,*hit=nullptr;int score=-1;
        for(auto &v:set){
            if(v.tag==e.line){hit=&v;break;}
            int slack=std::abs(e.tic-v.deadline);
            if(e.tic>v.deadline+32)slack+=100000000;
            if(v.tag<0)slack=INT_MAX;
            if(!victim||slack>score||(slack==score&&v.deadline<victim->deadline)){
                victim=&v;score=slack;
            }
        }
        U key=(e.pc<<7)|(offset?(U(e.sub)<<1):0)|bool(hit);
        auto &g=ghost[e.line];
        if(g.t>0)periods[g.key]=std::max(1,e.tic-g.t);
        g={e.tic,key};
        int span=std::max(1,periods[key]);
        if(roi)s.total++;
        if(!hit){
            if(roi){s.read+=!e.wr;s.write+=e.wr;s.per[e.part]++;}
            if(bypass&&!e.wr&&span>score){s.special+=roi;return;}
            if(roi)s.dirty+=victim->dirty;
            *victim={e.line,e.tic+span,e.wr};
        }else{
            hit->deadline=e.tic+span;hit->dirty|=e.wr;
        }
    }
};
static void simulate(std::vector<Event>&stream,const std::string&label,const Shape&q,int kind,int count,int warm,const std::vector<int>&sizes={32,64}){
    prepare(stream);
    bool extras=std::getenv("EXTRA");
    for(int kb:sizes){
        Tracker d;
        std::vector<Sim> sims;
        for(int j=0;j<TOTAL;j++)sims.emplace_back(kb,j);
        for(const auto&e:stream){
            int id=d.take(e),live=d.active(e.tic);
            for(auto &sim:sims)sim.read(e,d,id,live,e.tic>warm);
        }
        auto print=[&](const char*name,int changed,const Counters&s){
            std::cout<<label;
            for(auto v:{q.m,q.n,q.k,q.mr,q.nr,q.nc,q.order,q.offset,q.ashift,q.cshift,kind,count,warm})std::cout<<","<<v;
            std::cout<<","<<s.total<<","<<s.owned<<","<<s.dual<<","<<changed<<","<<kb<<","<<name<<","<<s.read<<","<<s.write<<","<<s.dirty<<","<<s.special;
            for(auto x:s.per)std::cout<<","<<x;
            std::cout<<"\n";
        };
        for(int j=0;j<TOTAL;j++)print(modes[j],d.changes,sims[j].s);
        if(extras){
            Tracker sub;
            Sim pair(kb,RING),single(kb,RING_ONE);
            Deadline ph(kb,true,false),alloc(kb,false,false),off(kb,true,true);
            for(const auto&e:stream){
                int id=sub.take(e,true),live=sub.active(e.tic);bool roi=e.tic>warm;
                pair.read(e,sub,id,live,roi);single.read(e,sub,id,live,roi);
                ph.read(e,roi);alloc.read(e,roi);off.read(e,roi);
            }
            print("byte16",sub.changes,pair.s);
            print("byte1",sub.changes,single.s);
            print("phg32",0,ph.s);print("phg32alloc",0,alloc.s);print("phg32off",0,off.s);
        }
    }
}
