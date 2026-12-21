// Passive observation of checker events after architectural matching.
// Regions 0..3 are startup, driver, selected calls and verification.
// Attribute a gap to the next retirement. Later slots in its cycle add zero.
#include <cassert>
static struct Region {
    unsigned first, last, charged, instructions, cond, taken, errors, targets;
    Profile site[16384];
} window[4];
static unsigned boundary, bodyResume, callResume, ra, slot, lastCycle;
static bool entries[16384];

static void start_regions() {
    const char* path=std::getenv("TC_ENTRY_LIST");
    if (!path) std::abort();
    FILE* f=std::fopen(path,"r");
    if (!f || std::fscanf(f,"%u",&boundary)!=1 || !boundary) std::abort();
    unsigned addr=0;
    while (std::fscanf(f,"%u",&addr)==1) {
        if (addr>=65536 || addr%4) std::abort();
        entries[addr/4]=true;
    }
    if (!std::feof(f) || std::fclose(f)) std::abort();
}

static void observe_region(const Event& q,int prediction,int target) {
    const unsigned pc=q.pc;
    if (!pc || pc>=65536 || pc%4) std::abort();
    if (pc==callResume) {
        if (slot!=2) std::abort();
        slot=1;
        callResume=0;
    }
    if (pc==bodyResume) {
        if (slot!=1) std::abort();
        slot=3;
        bodyResume=0;
    }
    if (pc==boundary) {
        if (slot!=0 || !ra) std::abort();
        slot=1;
        bodyResume=ra;
    }
    if (slot==1 && entries[pc/4]) {
        if (!ra) std::abort();
        slot=2;
        callResume=ra;
    }
    Region& w=window[slot];
    if (!w.instructions++) w.first=cycles;
    w.last=cycles;
    w.charged+=cycles-lastCycle;
    lastCycle=cycles;
    if (q.flags&1u) {
        Profile& s=w.site[pc>>2];
        const bool actual=(q.flags&2u)!=0;
        const bool wrong=int(actual)!=prediction;
        const bool targetMiss=prediction && actual && q.next!=unsigned(target);
        w.cond++;
        w.taken+=actual;
        w.errors+=wrong;
        w.targets+=targetMiss;
        s.count++;
        s.actual+=actual;
        s.errors+=wrong;
        s.targets+=targetMiss;
    }
    if (q.rd==1) ra=q.value;
}

static void report_regions() {
    if (slot!=3 || callResume || bodyResume || cycles!=lastCycle) std::abort();
    for (unsigned i=0;i<4;++i) {
        const Region& w=window[i];
        std::printf("RPH %u %u %u %u %u %u %u %u %u\n",i,w.first,w.last,w.charged,
                    w.instructions,w.cond,w.taken,w.errors,w.targets);
        for (unsigned pc=0;pc<16384;pc++) {
            const Profile& s=w.site[pc];
            if (s.count)
                std::printf("SPH %u %u %u %u %u %u\n",i,4*pc,s.count,s.actual,s.errors,s.targets);
        }
    }
}
