// Cycle oracle. Use complete packet keys and ordinary integers instead of encoded tags.
#include "VProbe.h"
#include "verilated.h"
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <utility>
#include <deque>
static unsigned cycle, resets, looks, changes, flushes, enabled, replaces;
static const char *scenario;
#define CHECK(x) do {if(!(x)) {std::fprintf(stderr,"FAIL %s cycle %u line %d %s\n",scenario,cycle,__LINE__,#x); std::abort();}} while(0)

struct Entry {
    int key=-1, pos=0, trip=0, confidence=0, age=0;
    bool body=false;
};
struct Request {int key=-1; bool dir=false;};
struct Model {
    Entry sets[32][3];
    Request pending[32];
    int seed=0;
    bool take=false, vote=false;
    static int index(int key) {return ((key/2)^(key/64))%32;}
    // A hit uses the committed run length plus any older body predictions.
    std::pair<bool,bool> predict(int key,bool full) const {
        for(const Entry &e:sets[index(key)]) {
            if(e.key!=key || e.confidence!=3 || e.trip<3) continue;
            int position=e.pos;
            for(auto p:pending) if(p.key==key) {
                if(p.dir!=e.body) return {false,false};
                position++;
            }
            if(position==e.trip) return {true,!e.body};
            if(full && position<e.trip) return {true,e.body};
        }
        return {false,false};
    }
    void train(int key,bool actual,bool wrong) {
        Entry *row=sets[index(key)];
        for(int i=0;i<3;i++) {
            Entry &e=row[i];
            if(e.key!=key) continue;
            if(actual==e.body) {
                if(e.pos<1023) e.pos++;
                else e.trip=e.age=0;
                if(e.pos>e.trip) e.confidence=0;
            } else {
                bool match=e.pos==e.trip && e.pos>=3 && e.pos<1023;
                e.confidence=match?std::min(e.confidence+1,3):0;
                e.age=match?std::min(e.age+1,3):0;
                e.trip=e.pos;
                if(e.pos==0) { e.body=actual; e.pos=1; }
                else e.pos=0;
            }
            return;
        }
        if(!wrong) return;
        int victim=seed;
        seed=(seed+1)%3;
        for(int i=0;i<3;i++) if(row[i].key<0 || row[i].age<row[victim].age) victim=i;
        if(row[victim].age>0) row[victim].age--;
        else {
            replaces+=row[victim].key!=-1;
            row[victim]=Entry{};
            row[victim].key=key;
            row[victim].body=!actual;
        }
    }
    uint32_t mask() const {
        uint32_t bits=0;
        for(unsigned i=0;i<32;i++) if(pending[i].key>=0) bits|=uint32_t(1)<<i;
        return bits;
    }
};

struct Fixture {
    VProbe d;
    Model oracle;
    static constexpr int K=0x2142;
    unsigned mode;
    Fixture(unsigned m):mode(m) {idle();}
    void idle() {
        d.clk=d.rst=d.lookup=d.save=d.flush=d.train=d.wrong=0;
        d.savedDirection=d.actual=d.raw=d.ignorePred=0;
        d.btb=d.regular=d.full=1; d.kind=2;
        d.lookupKey=d.saveKey=d.trainKey=K;
        d.saveId=d.trainId=d.badId=0;
        d.savedOffset=d.trainOffset=3;
    }
    void comb() {
        d.eval();
        CHECK(d.liveCopy==d.liveWire && d.dirCopy==d.dirWire);
    }
    void step() {
        ++cycle; comb();
        if(d.rst) {
            oracle=Model{};
            resets++;
        } else {
            // Compare on the pre-edge state with the new save replacing its old slot.
            Request held=oracle.pending[d.saveId];
            if(d.save) oracle.pending[d.saveId]=d.regular?Request{int(d.saveKey),bool(d.savedDirection)}:Request{};
            auto answer=oracle.predict(d.lookupKey,d.full);
            CHECK(answer.first==d.liveWire && answer.second==d.dirWire);
            if(d.lookup) {
                looks++; enabled+=answer.first;
                oracle.take=answer.first;
                oracle.vote=answer.second;
            }
            oracle.pending[d.saveId]=held;
            if(d.train) {
                oracle.pending[d.trainId]=Request{};
                oracle.train(d.trainKey,d.actual,d.wrong);
                changes++;
            }
            if(d.flush) {
                flushes++;
                // Walk the circular interval instead of comparing modular distances.
                for(unsigned i=d.badId;;i=(i+1)%32) {
                    oracle.pending[i]=Request{};
                    if(i==d.saveId) break;
                }
            } else if(d.save) {
                oracle.pending[d.saveId]=d.regular?Request{int(d.saveKey),bool(d.savedDirection)}:Request{};
            }
        }
        d.clk=1; comb();
        CHECK(d.useLoop==oracle.take && d.direction==oracle.vote);
        CHECK(d.pendingMask==oracle.mask());
        d.clk=0; comb();
        idle();
    }
    void reset() {idle(); d.rst=1; step();}
    void update(bool bit,bool bad=false,int key=K,int id=19) {
        d.train=1; d.trainKey=key; d.trainId=id; d.actual=bit; d.wrong=bad; step();
    }
    void episode(unsigned n,bool body,int key=K) {
        for(unsigned j=0;j<n;j++) update(body,false,key);
        update(!body,false,key);
    }
    void stable(unsigned n,bool body,int key=K) {
        update(!body,true,key);
        for(int i=0;i<4;i++) episode(n,body,key);
    }
    void query(bool use,bool choice=false,bool full=true,int key=K) {
        d.lookup=1; d.lookupKey=key; d.full=full;
        step();
        CHECK(bool(d.useLoop)==use && (!use || bool(d.direction)==choice));
    }
    void enqueue(int id,bool dir) {
        d.save=1; d.saveId=id; d.savedDirection=dir;
    }
    void stableChecks() {
        scenario="stable/limits";
        for(bool body:{false,true}) for(unsigned n:{2u,3u,17u,1022u,1023u,1024u}) {
            reset(); stable(n,body);
            bool eligible=n>=3 && n<=1022;
            query(eligible,body);
            query(false,false,false);
            for(unsigned i=0;i<n;i++) update(body);
            query(eligible,!body,false);
            update(body); query(false);
        }
        scenario="variable and confidence";
        reset();
        for(int i=0;i<6;i++) episode(5,true);
        query(false); // no allocation in the absence of a native miss
        update(false,true);
        for(int i=0;i<3;i++) {episode(5,true);query(false);}
        episode(5,true); query(true,true);
        episode(3,true); query(false);
        for(int i=0;i<3;i++) episode(3,true);
        query(true,true);
        for(int i=0;i<3;i++) update(true);
        query(true,false);
        update(true); query(false);
    }
    void pendingChecks() {
        scenario="speculation, stalls, suppression, wrap";
        reset(); stable(4,true);
        for(unsigned i:{29u,30u,31u}) {enqueue(i,true);step();}
        enqueue(0,true); query(true,false,false);  // forwarded fourth body
        enqueue(1,false); step();
        for(int i=0;i<7;i++) {d.lookupKey=K^17;step();CHECK(d.useLoop && !d.direction);}
        query(false); // no override while the exit is in flight
        d.flush=1; d.badId=31; enqueue(2,true); step();
        CHECK(d.pendingMask==0x60000000u);
        query(true,true);
        enqueue(31,true);step();
        d.train=1;d.trainId=29;d.actual=1;enqueue(0,true);
        query(true,false,false); // pending-to-trained handoff counts once
        query(true,false,false);
        enqueue(30,false);d.regular=0;query(true,true); // overwrite old slot
        enqueue(31,true); d.train=1;d.trainId=31;d.actual=1;step();
        CHECK((d.pendingMask & 0x80000000u)!=0);
        scenario="inclusive flush at stalled tail";
        reset(); stable(3,false);
        for(int i:{30,31,0,1,2}) {enqueue(i,false);step();}
        d.flush=1; d.badId=31; d.saveId=1; d.save=0; step();
        CHECK(d.pendingMask==0x40000004u); // slot 1 was cleared even without a save
        query(true,false);
        enqueue(3,false);query(true,true);
        enqueue(4,true);query(false);
        reset();
        CHECK(!d.useLoop && !d.pendingMask);
        scenario="32 in flight";
        stable(32,true);
        for(int i=0;i<32;i++) {enqueue(i,true);step();}
        query(true,false); enqueue(31,true);query(true,false);
        enqueue(31,false);query(false);
    }
    void aliases() {
        scenario="three ways, colliding index, different tags";
        reset();
        for(int i=0;i<3;i++) stable(5+i,true,K+2048*i);
        for(int i=0;i<3;i++) query(true,true,true,K+2048*i);
        query(false,false,true,K^1);
        query(false,false,true,K+6144);
        for(int i=0;i<10;i++) update(false,true,K+6144);
        unsigned survivors=0;
        for(int i=0;i<3;i++) {d.lookup=1;d.lookupKey=K+2048*i;step();survivors+=d.useLoop;}
        CHECK(survivors==2);
    }
    // Stream-level oracle independent of the replacement/count model. A saved
    // exit inhibits predictions until it retires. IDs are never reused live.
    void pipeline() {
        scenario="known stream with delayed save and retirement";
        std::mt19937 random(988943);
        for(bool body:{false,true}) for(bool all:{false,true}) for(int len:{5,17,33,127}) {
            reset(); stable(len,body);
            std::deque<std::pair<unsigned,bool>> work;
            unsigned sent=0;
            bool forward=false;
            for(unsigned t=0;t<700;t++) {
                d.full=all;
                if(forward) {
                    unsigned last=sent-1;
                    bool dir=last%(len+1)==unsigned(len)?!body:body;
                    enqueue(last%32,dir);
                    work.emplace_back(last%32,dir);
                }
                bool waiting=false;
                for(auto x:work) waiting|=x.second!=body;
                bool drain=work.size()>=12 || (work.size()>1 && random()%5);
                if(drain) {
                    d.train=1;
                    d.trainId=work.front().first;
                    d.actual=work.front().second;
                    work.pop_front();
                }
                forward=random()%4!=0;
                d.lookup=forward;
                step();
                if(forward) {
                    bool exit=sent%(len+1)==unsigned(len);
                    bool available=!waiting && (all || exit);
                    CHECK(bool(d.useLoop)==available);
                    if(available) CHECK(bool(d.direction)==(exit?!body:body));
                    sent++;
                }
            }
            CHECK(sent>400);
        }
    }
    void gates() {
        scenario="patch prediction, metadata and training gates";
        reset();
        // Train through the gated instance. Each save supplies its own raw prediction.
        auto send=[&](bool outcome,bool error) {
            d.save=1; d.raw=outcome^error; d.savedDirection=d.raw; step();
            d.train=1; d.actual=outcome; d.wrong=error; comb();
            CHECK(d.gateTrain && d.gatePrev==(outcome^error));
            step();
        };
        send(false,true);
        for(int n=0;n<4;n++) {send(true,false);send(true,false);send(true,false);send(false,false);}
        d.lookup=1; step(); CHECK(d.gateReady==(mode==2));
        send(true,false);send(true,false);send(true,false);
        d.lookup=1;step();
        CHECK(d.gateReady && !d.gateVote);
        for(int i=0;i<16;i++) {
            d.btb=i&1; d.ignorePred=(i>>1)&1; d.kind=i>>2; d.raw=1;
            bool enabledHere=(mode!=0) && d.btb && !d.ignorePred && d.kind==2;
            comb();
            CHECK(bool(d.gateOn)==enabledHere && bool(d.gateChoice)==!enabledHere);
            step(); // held opinion during stalls
            CHECK(d.gateReady && !d.gateVote);
        }
        d.save=1;d.saveId=9;d.raw=1;step();
        d.train=1;d.trainId=9;d.trainOffset=5;comb();CHECK(!d.gateTrain && d.gatePrev);
        d.trainOffset=3;comb();CHECK(d.gateTrain && d.gatePrev);step();
        for(unsigned i=0;i<4;i++) {
            d.save=1;d.saveId=9;d.kind=i;d.btb=i!=2;step();
            d.train=1;d.trainId=9;comb();CHECK(!d.gateTrain);step();
        }
    }
    void fuzz() {
        scenario="seeded differential";
        std::mt19937 r(310187);
        for(unsigned i=0;i<25000;i++) {
            if(i%1024==0) {reset();stable(5,true);}
            auto key=[&](){return (r()%3)?K:((r()%2)?K+2048*(r()%7):r()%32768);};
            d.lookupKey=key();d.saveKey=key();d.trainKey=key();
            d.lookup=r()%4!=0; d.save=r()%2; d.regular=r()%5!=0; d.full=r()%2;
            d.train=r()%3==0; d.actual=r()%2; d.wrong=r()%4==0;
            d.flush=r()%11==0; d.savedDirection=r()%2;
            d.badId=r()%32; d.trainId=r()%32; d.saveId=r()%32; step();
        }
    }
};
int main(int argc,char **argv) {
    Verilated::commandArgs(argc,argv);
    Fixture f(std::atoi(argv[2]));
    f.stableChecks();f.pendingChecks();f.aliases();f.pipeline();f.gates();f.fuzz();
    std::printf("PASS mode=%u cycles=%u resets=%u lookup=%u predictions=%u training=%u flush=%u replacements=%u\n",
        f.mode,cycle,resets,looks,enabled,changes,flushes,replaces);
}
