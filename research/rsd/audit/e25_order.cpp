// A witness for query-before-restore vs restore-before-query. This uses the
// released learner only. It does not claim a particular run executed this case.
#include "../e25/spec.hpp"
#include <cassert>
#include <iostream>
#ifdef NDEBUG
#error Enable assertions
#endif
int main(){
    LoopControlTest model;
    const unsigned pc=0x2080;
    for(unsigned trip=0;trip<16;++trip){
        for(unsigned n=0;n<4;++n)model.train(pc,true);
        model.train(pc,false);
    }
    model.restore();
    assert(model.query(pc)==1 && model.table.predict(pc)==1);
    for(int n=0;n<4;++n)model.query(pc,true,true);
    const int before=model.query(pc);
    model.restore();
    const int after=model.query(pc);
    assert(before==0 && after==1);
    std::cout<<"Four pending taken iterations give prediction "<<before
             <<" before restore and "<<after<<" after restore\n";
}
