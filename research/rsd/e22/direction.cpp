// One instance per simulator process. Only the selected model supplies predictions.
#include "tage.hpp"
#include "models.hpp"
#include "loop.hpp"
#include "smaller.hpp"
#include <cassert>
#include <cstdio>
static CompactTage normal;
static SmallerTage trimmed;
static LoopControl adjunct;
static Yags yags;
static Gehl gehl;
static unsigned calls, reads;
extern "C" int e22_read(int m,int p,int h){
    ++reads;
    if(m==1)return normal.predict(p,h);
    if(m==2)return gehl.predict(p,h);
    if(m==3)return yags.predict(p,h);
    if(m==4||m==5){
        int overrideDir=adjunct.predict(p);
        return overrideDir>=0 ? overrideDir : (m==4 ? trimmed.predict(p,h) : normal.predict(p,h));
    }
    if(m==6)return trimmed.predict(p,h);
    assert(false);return 0;
}
extern "C" void e22_update(int m,int p,int h,int y){
    ++calls;
    if(m==1||m==5)normal.train(p,h,y);
    if(m==2)gehl.train(p,h,y);
    if(m==3)yags.train(p,h,y);
    if(m==4||m==6)trimmed.train(p,h,y);
    if(m==4||m==5)adjunct.train(p,y);
}
extern "C" void e22_report(){std::printf("MODEL_EVENTS %u %u\n",reads,calls);}
