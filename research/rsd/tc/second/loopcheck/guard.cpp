// Independent five-place FIFO + delayed retirement and circular pending scoreboard.
#include "VGuardProbe.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
static unsigned tick=0, drops=0, services=0, excluded=0, boundaries=0;
#define CHECK(x) do {if(!(x)){std::fprintf(stderr,"guard failure at %u line %d %s\n",tick,__LINE__,#x);std::abort();}}while(0)
struct Service {int id=-1; bool eligible=false;};
struct Test {
    VGuardProbe d;
    std::deque<Service> fifo;
    Service current;
    uint32_t pending=0,backed=0;
    static uint32_t bit(int id) {return uint32_t(1)<<id;}
    void edge(int tail=0,bool save=false,int redirect=-1,int incoming=-1,
              bool regular=true,bool matching=true,bool reset=false) {
        tick++;
        d.clk=0;d.rst=reset;d.en1=save;d.saveId=tail;d.regular=regular;
        d.flush=redirect>=0;d.badId=d.flush?redirect:0;
        d.incoming=incoming>=0;d.updateId=d.incoming?incoming:0;
        d.actualOffset=matching?3:4; d.valid=(tick%3)!=0;
        d.eval();
        if(reset) {
            fifo.clear();current=Service{};pending=0;
        } else {
            CHECK(fifo.size()<=5);
            bool pop=!d.flush && !fifo.empty();
            bool room=fifo.size()<5 || pop;
            CHECK(bool(d.room)==room);
            CHECK(bool(d.active)==(current.id>=0));
            if(current.id>=0) {
                CHECK(d.activeId==current.id);
                bool match=current.eligible && (backed&bit(current.id));
                CHECK(bool(d.matched)==match);
                services++;
                excluded+=!match;
                pending&=~bit(current.id);
            }
            current=pop?fifo.front():Service{};
            if(pop) fifo.pop_front();
            if(incoming>=0) {
                if(room) fifo.push_back(Service{incoming,matching});
                else {pending&=~bit(incoming);drops++;}
            }
            if(save) {
                if(regular) backed|=bit(tail); else backed&=~bit(tail);
            }
            if(d.flush) {
                if(!save && redirect!=tail && (pending&bit(tail))) boundaries++;
                pending&=~bit(redirect);
                for(int j=redirect;j!=tail;j=(j+1)%32) pending&=~bit(j);
                if(save) pending&=~bit(tail);
            } else if(save) {
                if(regular) pending|=bit(tail); else pending&=~bit(tail);
            }
        }
        d.clk=1;d.eval();
        CHECK(d.mask==pending);
        CHECK(bool(d.active)==(current.id>=0));
        if(current.id>=0) CHECK(d.activeId==current.id);
        d.clk=0;d.eval();
    }
    void clear(){edge(0,false,-1,-1,true,true,true);}
    void fill(){clear();for(int i=0;i<32;i++) edge(i,true);CHECK(pending==0xffffffffu);}
    void boundariesAll() {
        for(int head=0;head<32;head++) for(int tail=0;tail<32;tail++) for(int save=0;save<=1;save++) {
            fill();edge(tail,save,head);
            CHECK(!(pending&bit(head)));
            if(head!=tail) CHECK(bool(pending&bit(tail))==!save);
        }
    }
    void serviceAndLoss() {
        fill();
        // Four memory slots and one independent output register. Redirects block dequeuing.
        for(int i=0;i<5;i++) edge(31,false,30,i);
        CHECK(fifo.size()==5);
        edge(31,false,30,5);
        CHECK(!(pending&bit(5)) && (pending&bit(31)));
        // A simultaneous pop creates room even when the FIFO had been full.
        edge(31,false,-1,6);
        CHECK(fifo.size()==5 && current.id==0 && (pending&bit(6)));
        // Retire id 0, drop id 7, retain older tail 31, kill interval 29..30.
        edge(31,false,29,7);
        CHECK(!(pending&bit(0)) && !(pending&bit(7)) && (pending&bit(31)));
        for(int i=0;i<7;i++) edge();
        CHECK(fifo.empty() && current.id<0 && (pending&255u)==0);
        // Retirement independent of eligibility. The offset mismatch is never trained.
        edge(0,false,-1,8,true,false);edge();edge();CHECK(!(pending&bit(8)));
        edge(9,true,-1,-1,false);edge(0,false,-1,9);edge();edge();
        // Replacing a retiring slot with a valid new prediction wins.
        edge(0,false,-1,10);edge();edge(10,true);CHECK(pending&bit(10));
        edge(0,false,-1,11);edge();edge(11,true,-1,-1,false);CHECK(!(pending&bit(11)));
        // Three operations on separate IDs, including same-cycle save and lost update.
        fill();
        for(int i=0;i<5;i++) edge(29,false,28,i);
        edge(12,true,11,10);
        CHECK(!(pending&bit(10)) && !(pending&bit(11)) && !(pending&bit(12)));
        clear(); CHECK(fifo.empty() && current.id<0 && !pending);
    }
};
int main(int argc,char **argv) {
    Verilated::commandArgs(argc,argv);
    Test test;
    test.boundariesAll();
    CHECK(boundaries==32*31);
    test.serviceAndLoss();
    CHECK(drops==3 && excluded==2 && services==10);
    std::printf("PASS guard cycles=%u intervals=2048 occupied_stalled_tails=%u drops=%u retired=%u untrained=%u\n",
        tick,boundaries,drops,services,excluded);
}
