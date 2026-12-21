// Directed unit checks for properties hidden by aggregate simulator output.
#include "route.hpp"
int main(){
    LiveRouter r;
    r.mode=5;r.warm=0;
    assert(!r.ask(1,0,1,false,true));
    r.observe(1,0,false,true);
    assert(r.slots[0].score==0 && r.pending.size()==1);
    r.train(1,0,20,false,true);
    assert(r.slots[0].score==19);
    r.refresh();
    assert(r.slots[0].score==9 && r.selected.size()==1);
    assert(r.ask(2,0,25,false,true));
    r.observe(2,0,true,false);
    assert(r.slots[0].score==9);
    r.train(2,0,40,true,false);
    assert(r.slots[0].score==-6);
    r.refresh();
    assert(r.slots[0].score==-3 && r.selected.empty());
    for(unsigned i=0;i<20;i++)r.slots[i]={4*(19-i),1};
    r.refresh();
    assert(r.selected.size()==16 && r.selected.front()==0 && r.selected.back()==60);
    for(unsigned i=0;i<513;i++){
        bool y=r.ask(3+i,0,50+i,false,true);
        assert(y==(i<512));
        r.observe(3+i,0,y,true);
        r.train(3+i,0,50000+i,y,true);
    }
    assert(!r.pending.size() && !r.tokens && r.sat==512 && r.slots[0].score==32767);
    // Folded index collision, full PC identity and saved selector.
    uint64_t pc=257*4;
    assert(!r.ask(516,pc,50520,false,true));
    r.observe(516,pc,false,true);
    r.train(516,pc,50527,false,true);
    assert(r.slots[0].tag==pc && r.slots[0].score==7 && r.evicts==1);
    assert(r.selected.front()==0 && r.selected.back()==60);
    r.finish();
}
