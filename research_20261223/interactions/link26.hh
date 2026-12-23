#pragma once
#include "trace26.hh"
#include <bit>
namespace links {
// A target learns one or two static source links. Source and target keys are 16-bit hashes.
// Reverse tables are used only for training after the target value becomes available.
// The validation bank replays the same history boundary sampled by the dispatch bank.
constexpr int MAX=2,HIST=64;
enum Mode {RAR,EQ,POS,DEL,DELLOAD,DELNOSTORETARGET,COUNT};
constexpr const char* labels[]={"rar","eq","pos","delta","load","norecent"};
inline U mix(U x) {
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
inline int hash(U x){return mix(x)>>48;}
struct Ref {
    U pc,ea,v,path;
    int n,size,begin=-1,src=0,tgt=0;
    bool write=false,target=false,miss=false,stack=false;
    bool valid()const{return size>0&&size<=8;}
};
struct Bank {
    // At most one entry per source hash bucket. Reuse before eviction allowed up to HIST memory events.
    struct Cell {int key=-1,i=-1;};
    std::vector<Cell> source,byval,bypage,byea;
    int at=0;
    const std::vector<Ref>&q;
    bool train;
    Bank(const std::vector<Ref>&r,int ns,int nv,bool t):source(ns),byval(nv),bypage(nv),byea(nv),q(r),train(t){}
    static void insert(std::vector<Cell> &b,int key,int i){b[key&(b.size()-1)]={key,i};}
    int find(const std::vector<Cell> &b,int key)const{
        auto &c=b[key&(b.size()-1)];
        if(c.key!=key||c.i<at-HIST||!q[c.i].valid())return -1;
        return c.i;
    }
    void add(){
        auto &r=q[at];insert(source,r.src,at);
        if(train&&r.valid()){
            insert(byval,hash(r.v),at);insert(bypage,hash(r.v>>12),at);
            insert(byea,hash(r.ea*16+r.size),at);
        }
        ++at;
    }
};
struct Slot {
    int source=-1,run=0,delta=0,absent=0;
    bool match(const Slot&e)const{return e.source==source&&e.delta==delta;}
};
struct Row {int tag=-1;Slot slots[MAX];};
struct Out {
    int index=-1,run=0,delta=0;
    U value=0;
    void offer(int i,int c,int d,U v){
        if(c>run||(c==run&&index<i)){index=i;run=c;delta=d;value=v;}
    }
};
struct Table {
    Mode mode;int slots;
    std::vector<Row> rows;
    Table(Mode m,int n,int k):mode(m),slots(k),rows(n){}
    int lookup(const Bank&b,int key)const{
        if(key<0)return -1;
        if(mode==POS){
            int i=b.at-key;
            if(i<0||!b.q[i].valid())return -1;
            return i;
        }
        int i=b.find(b.source,key);
        return (i<0||(mode==DELLOAD&&b.q[i].write))?-1:i;
    }
    Out predict(const Bank&b,const Ref&t)const{
        auto &r=rows[t.tgt&(rows.size()-1)];Out p;
        if(r.tag!=t.tgt)return p;
        for(int k=0;k<slots;k++){
            auto &s=r.slots[k];
            if(!s.run)continue;
            int i=lookup(b,s.source);
            if(i>=0)p.offer(i,s.run,s.delta,b.q[i].v+U(s.delta));
        }
        return p;
    }
    void feedback(const Bank&b,const Ref&t,bool recent){
        if(mode==DELNOSTORETARGET&&recent)return; // diagnostic training filter. Not used for target gating.
        auto &r=rows[t.tgt&(rows.size()-1)];
        if(r.tag!=t.tgt){r={};r.tag=t.tgt;}
        for(int k=0;k<slots;k++){
            auto &s=r.slots[k];
            int i=lookup(b,s.source);
            if(i<0){if(++s.absent>=8)s={};continue;}
            const auto &a=b.q[i];s.absent=0;
            if(t.v==a.v+U(s.delta) && (mode!=RAR||(a.ea==t.ea&&a.size==t.size)))s.run=std::min(127,s.run+1);
            else s.run=0;
        }
        auto install=[&](int i,int d){
            if(i<0)return;
            Slot s{mode==POS?b.at-i:b.q[i].src,1,d};
            if(lookup(b,s.source)!=i)return; // same static source overwritten since reverse-table allocation
            int victim=-1;
            for(int k=0;k<slots;k++){
                auto &cur=r.slots[k];
                if(cur.match(s))return;
                if(cur.run==0&&(victim<0||cur.source<0))victim=k;
            }
            if(victim<0)return;
            r.slots[victim]=s;
        };
        if(mode==RAR){
            int i=b.find(b.byea,hash(t.ea*16+t.size));
            if(i>=0&&t.v==b.q[i].v)install(i,0);
            return;
        }
        int i=b.find(b.byval,hash(t.v));install(i,0);
        if(mode==EQ)return;
        int k=b.find(b.bypage,hash(t.v>>12));
        if(k>=0)install(k,int(t.v&4095)-int(b.q[k].v&4095));
    }
};
struct Strong {
    struct Predictor {
        U last=0,delta=0;
        int run=0,sr=0,pending=0;
        void update(U v){
            if(run){sr=v-last==delta?std::min(255,sr+1):1;delta=v-last;}
            run=last==v?std::min(255,run+1):1;last=v;--pending;assert(pending>=0);
        }
    };
    std::unordered_map<U,Predictor> p[4];
    static U key(const Ref&t,int k){
        constexpr int widths[]={0,4,12,24};
        return mix(t.pc)^(t.path&((1ULL<<widths[k])-1));
    }
    void feedback(const Ref&t){for(int k=0;k<4;k++)p[k][key(t,k)].update(t.v);}
    Out predict(const Ref&t){
        Out r;
        for(int k=0;k<4;k++){
            auto &s=p[k][key(t,k)];r.offer(-1,s.run,0,s.last);s.pending++;
        }
        for(int k=0;k<4;k++){
            auto &s=p[k][key(t,k)];r.offer(-1,s.sr,0,s.last+U(s.pending)*s.delta);
        }
        return r;
    }
};
}
