// Independent pre-edge replay. Read one uncompressed life log on stdin.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <vector>
using namespace std;
using U=unsigned;
using H=uint64_t;
static U tick;
#define REQUIRE(x) do { if(!(x)){ fprintf(stderr, "tick %u line %d failed %s\n", tick,__LINE__,#x); exit(1);} } while(0)

static H hexfield(const char*& p) {
    H x=0;
    REQUIRE(*p==' ');
    const char *start=++p;
    while(*p!=' ' && *p!='\n') {
        U d=*p>='a'? *p-'a'+10:*p-'0';
        REQUIRE(d<16 && (d<10 || *p>='a'));
        x=(x<<4)|d;
        ++p;
    }
    REQUIRE(p>start && p-start<=16);
    return x;
}
static U fold(U x,U b) {
    U r=0;
    for(;x;x>>=b) r^=x;
    return r&((1u<<b)-1);
}
static U compute(U pc,H h,U w,U mode) {
    U mask=(1u<<w)-1, x=h&mask, y=(h>>w)&mask;
    U row=fold(pc&0xffffff,8)^fold(x,8);
    U tag=(pc&511)^fold(x^(x>>1)^((x&1)<<(w-1)),9);
    if(mode && (mode==2 ? (y&1) : x==y)) {
        if(mode!=3) row^=128;
        if(mode!=4) tag^=256;
    }
    return row*512+tag;
}
struct Request {
    U train, read, pc, id, bits;
    array<U,4> key;
    U matched=0, won=0;
    bool regular() const {return bits&16;}
    bool prev() const {return bits&8;}
    bool alt() const {return bits&4;}
    bool finaldir() const {return bits&2;}
    bool y() const {return bits&1;}
};
struct Alloc {U train,k,row,tag,old,sign,pc;};
struct Life {
    U alloc=0, replaced=0, unused=0, sameTag=0, live=0, liveUnused=0;
    U providers=0, implicit=0, preErrors=0, overrides=0, beatAlt=0, lostAlt=0;
    U lateReplace=0, crossed=0;
};
struct Demand {
    U hits=0, samePC=0, wrong=0, disagree=0, fix=0, harm=0, overrideCount=0, reservedFix=0, reservedHarm=0;
    U sameWrong=0,sameFix=0,sameHarm=0, residentAtTrain=0;
};
struct Cell {U tag=0,pc=0,birth=0; bool used=false,sign=false;};
struct Commit {U edge; U *ctr; U value;};
static Life life[4];
static Demand demands[5][4]; // 0 shadow, 1 unlimited, 2/3 longest only, 4 single global slot
static Cell slot;
static U slotBank,slotKey;
static Cell table[4][256], shadow[4][256], evicted[4][1<<17];
static U ctr[4][2048], regular, services;
static deque<Commit> pending;
static vector<Request> requests;
static vector<Alloc> allocations;

static void advance(U t) {
    tick=t;
    while(!pending.empty() && pending.front().edge<t) {
        auto c=pending.front();
        *c.ctr=c.value;
        pending.pop_front();
    }
}
// The write samples before this edge. Its update commits on the following edge.
// Saturation with no change issues no assignment, including on back-to-back writes.
static void train(U k,U row,bool init,bool y) {
    U *p=&ctr[k][row];
    if(!init && *p==(y?3u:0u)) return;
    U next=init ? (y?2:1) : (y?*p+1:*p-1);
    REQUIRE(next<4);
    pending.push_back({tick+1,p,next});
}
static void countDemand(Request& r,U j,U k,const Cell& e) {
    auto& s=demands[j][k];
    bool err=r.finaldir()!=r.y(), clash=e.sign!=r.finaldir(), same=e.pc==r.pc;
    bool fix=err&&clash, harm=!err&&clash, overrideVote=r.finaldir()!=r.prev();
    ++s.hits;
    s.samePC+=same; s.wrong+=err; s.disagree+=clash;
    s.fix+=fix; s.harm+=harm; s.overrideCount+=overrideVote;
    s.reservedFix+=fix&&overrideVote; s.reservedHarm+=harm&&overrideVote;
    s.sameWrong+=same&&err; s.sameFix+=same&&fix; s.sameHarm+=same&&harm;
    r.matched|=1u<<(4*j+k);
}
static void readRegular(Request& r) {
    advance(r.read);
    ++regular;
    U best=0;
    bool prediction=ctr[0][r.pc&2047]>>1, alternate=prediction;
    for(U k=1;k<=3;++k) {
        U row=r.key[k]>>9;
        auto& cell=table[k][row];
        if(cell.tag==(r.key[k]&511)) {
            best=k;
            alternate=prediction;
            prediction=ctr[k][row]>>1;
        }
    }
    if(r.id<=3) {
        REQUIRE(best==r.id);
        REQUIRE(prediction==r.prev());
        REQUIRE(alternate==r.alt());
        if(best) {
            auto& s=life[best];
            auto& cell=table[best][r.key[best]>>9];
            ++s.providers; s.implicit+=!cell.birth;
            s.preErrors+=prediction!=r.y();
            s.overrides+=prediction!=r.finaldir();
            s.beatAlt+=prediction==r.y() && alternate!=r.y();
            s.lostAlt+=prediction!=r.y() && alternate==r.y();
            s.crossed+=cell.birth && cell.pc!=r.pc;
            cell.used=true;
            r.won=cell.birth;
        }
    } else if(r.id==4) REQUIRE(r.alt()==prediction);
    bool found[2]={};
    for(U k=3;k>r.id;--k) {
        U key=r.key[k], row=key>>9, tag=key&511;
        REQUIRE(table[k][row].tag!=tag);
        if(slotBank==k && slotKey==key) countDemand(r,4,k,slot);
        for(U j=0;j<2;++j) {
            auto& c=j?evicted[k][key]:shadow[k][row];
            if(!c.birth || c.tag!=tag) continue;
            countDemand(r,j,k,c);
            if(!found[j]) countDemand(r,j+2,k,c);
            found[j]=true;
        }
    }
}
static void applyTraining(const Request& r,const Alloc* a) {
    advance(r.train);
    if(r.regular()) {
        if(r.id>0 && r.id<=3)
            life[r.id].lateReplace+=r.won!=table[r.id][r.key[r.id]>>9].birth;
        if(r.matched) for(U j=0;j<5;++j) for(U k=1;k<=3;++k)
            if(r.matched&(1u<<(4*j+k)))
                demands[j][k].residentAtTrain+=table[k][r.key[k]>>9].tag==(r.key[k]&511);
    }
    train(0,r.pc&2047,false,r.y());
    if(r.id>0 && r.id<=3) train(r.id,r.key[r.id]>>9,false,r.y());
    if(!a) return;
    U k=a->k, row=a->row;
    REQUIRE(k>r.id && a->pc==r.pc && r.prev()!=r.y());
    REQUIRE(r.key[k]==row*512+a->tag);
    auto& old=table[k][row];
    REQUIRE(old.tag==a->old);
    REQUIRE(a->sign==(ctr[k][row]>>1));
    auto& s=life[k];
    ++s.alloc;
    if(old.birth) {
        ++s.replaced;
        s.unused+=!old.used;
        s.sameTag+=old.tag==a->tag;
        old.sign=a->sign;
        if(old.tag) {slotBank=k; slotKey=row*512+old.tag; slot=old;}
        shadow[k][row]=old;
        evicted[k][row*512+old.tag]=old;
    }
    old=Cell{a->tag,a->pc,tick,false,false};
    train(k,row,true,r.y());
}
static void run() {
    vector<Request*> reads;
    for(auto& r:requests) if(r.regular()) reads.push_back(&r);
    auto byTime=[](const Request *a,const Request *b){return a->read<b->read;};
    if(!is_sorted(reads.begin(),reads.end(),byTime)) sort(reads.begin(),reads.end(),byTime);
    size_t i=0,j=0;
    for(auto& r:requests) {
        while(i<reads.size() && reads[i]->read<=r.train) readRegular(*reads[i++]);
        const Alloc* a=nullptr;
        if(j<allocations.size() && allocations[j].train==r.train) a=&allocations[j++];
        applyTraining(r,a);
    }
    REQUIRE(i==reads.size() && j==allocations.size());
    for(U k=1;k<=3;++k) {
        auto& s=life[k];
        for(auto& c:table[k]) if(c.birth) {
            ++s.live;
            s.liveUnused+=!c.used;
        }
        REQUIRE(s.alloc==s.live+s.replaced);
        REQUIRE(s.providers-s.implicit>=s.alloc-s.unused-s.liveUnused);
        printf("life %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
               k,services,regular,s.alloc,s.replaced,s.unused,s.sameTag,s.live,s.liveUnused,
               s.providers,s.implicit,s.preErrors,s.overrides,s.beatAlt,s.lostAlt,s.lateReplace,s.crossed);
        for(U j2=0;j2<5;++j2) {
            const auto& z=demands[j2][k];
            REQUIRE(z.fix+z.harm==z.disagree);
            printf("demand %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
                   k,j2,z.hits,z.samePC,z.wrong,z.disagree,z.fix,z.harm,z.overrideCount,
                   z.reservedFix,z.reservedHarm,z.sameWrong,z.sameFix,z.sameHarm,z.residentAtTrain);
        }
    }
}
int main(int argc,char** argv) {
    REQUIRE(argc==2 || argc==3);
    FILE* prior=argc==3?fopen(argv[2],"wb"):nullptr;
    REQUIRE(argc==2 || prior);
    U mode=atoi(argv[1]);
    REQUIRE(mode<=4);
    char line[1024];
    bool done=false;
    while(fgets(line,sizeof(line),stdin)) {
        REQUIRE(!done && strchr(line,'\n'));
        if(line[1]!=' ' || (line[0]!='L' && line[0]!='A')) {
            if(!strncmp(line,"OBS cycles=",11)) done=true;
            if(prior) fputs(line,prior);
            printf("orig %s",line);
            continue;
        }
        const char* p=line+1;
        U t=hexfield(p);
        REQUIRE(t>=tick);
        tick=t;
        if(*line=='A') {
            U k=hexfield(p),row=hexfield(p),tag=hexfield(p),old=hexfield(p),sign=hexfield(p),pc=hexfield(p);
            REQUIRE(k>0 && k<=3 && row<256 && tag<512 && old<512 && sign<2);
            REQUIRE(allocations.empty() || allocations.back().train<t);
            allocations.push_back({t,k,row,tag,old,sign,pc});
        } else {
            U read=hexfield(p);
            if(prior) {fputc('Q',prior); fputs(p,prior);}
            U pc=hexfield(p);
            H h=hexfield(p);
            U id=hexfield(p),bits=hexfield(p);
            H keys=hexfield(p);
            REQUIRE(read>2048 && read<t && id<=5 && bits<=255);
            REQUIRE(requests.empty() || requests.back().train<t);
            Request r{t,read,pc,id,bits,{}};
            for(U k=1;k<=3;++k) {
                r.key[k]=compute(pc,h,2u<<k,mode);
                REQUIRE(r.key[k]==(keys&0x1ffff));
                keys>>=17;
            }
            REQUIRE(!keys);
            requests.push_back(r);
            ++services;
        }
        REQUIRE(*p=='\n');
    }
    REQUIRE(done && !requests.empty() && !allocations.empty());
    if(prior) REQUIRE(fclose(prior)==0);
    run();
}
