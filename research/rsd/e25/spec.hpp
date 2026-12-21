// E25. Reuse the existing independent loop learner and keep a speculative
// count per matched way. Mispredict and frontend clears resynchronize all
// entries to the latest serviced (not necessarily in-order) model.
#pragma once
#include "loop.hpp"
struct LoopControlTest {
    LoopControl table;
    unsigned live[3][4]{};
    unsigned hits=0, different=0, redirected=0, steps=0, resets=0;
    static_assert(3584 - 60*2 + 512 + 3*4*10 == 4096,"budget");
    void restore() {
        ++resets;
        for(int w=0; w<3; ++w)
            for(int i=0; i<4; ++i) live[w][i]=table.ways[w][i].count;
    }
    int query(unsigned pc,bool advance=false,bool taken=false) {
        const auto k=table.key(pc);
        for(int w=0; w<3; ++w){
            const auto &e=table.ways[w][k.rows[w]];
            if (!e.valid || e.tag!=k.tag) continue;
            auto &v=live[w][k.rows[w]];
            if (advance) {
                ++steps;
                v=(taken==e.body && v<1023) ? v+1 : 0;
            } else if (table.confident(e)) {
                ++hits;
                different+=v!=e.count;
                int dir=(v==e.trip ? !e.body : e.body);
                redirected+=dir!=table.predict(pc);
                return dir;
            }
            return -1;
        }
        return -1;
    }
    void train(unsigned pc,bool y) {
        const auto before=table;
        table.train(pc,y);
        const auto k=table.key(pc);
        for(int w=0;w<3;++w){
            const auto i=k.rows[w];
            const auto &b=before.ways[w][i], &a=table.ways[w][i];
            if(!b.valid || !a.valid || b.tag!=a.tag || b.body!=a.body)
                live[w][i]=a.count;
        }
    }
};
