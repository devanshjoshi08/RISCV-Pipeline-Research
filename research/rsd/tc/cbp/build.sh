#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$1
work=$2
mkdir "$work"
git -C "$src" archive 607496629452740887dc1b90a46834cc90dda1e0 |tar xf - -C "$work"
cd "$work"
make -C lib -j2 >lib-build.log 2>&1
c++ -std=c++17 -O3 cond_branch_predictor_interface.cc lib/libcbp.a -lz -o stock
cp "$here/word.hpp" .
python3 -B - <<'PY'
from pathlib import Path
p=Path('cbp2016_tage_sc_l.h')
s=p.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('#define LOGL 5', '''#include "word.hpp"
static unsigned tc_mode = selected();
static uint64_t tc_n=0, tc_hit=0, tc_use=0, tc_changed=0, tc_raw=0, tc_full=0;
#define LOGL 5''')
change('            predloop = getloop (PC, hist_to_use);', '''            predloop = getloop (PC, hist_to_use);
            if (pred_time_predict) {
                tc_n++;tc_hit+=LVALID;
                tc_use+=LVALID && hist_to_use.WITHLOOP>=0 && predloop!=tage_pred;
                const uint64_t h=hist_to_use.GHIST & 0xffffffffffull;
                tc_changed+=h!=tc_raw;
                tc_full+=tc_raw==((tc_raw&3)*0x5555555555ull);
                if (tc_mode<3) {
                    uint64_t p=(h&3)*0x5555555555ull;
                    uint64_t decoded=(((h^p)&0x80ffffffffull)==0) ? p : h;
                    assert(tc_mode==0 || ((decoded^tc_raw)&0x7fffffffffull)==0);
                }
            }''')
change('active_hist.GHIST = (active_hist.GHIST << 1) + (taken & (nextPC < PC));','''tc_raw=((tc_raw<<1)|(taken & (nextPC<PC)))&0xffffffffffull;
                active_hist.GHIST=tc_step(active_hist.GHIST,taken & (nextPC<PC),tc_mode);''')
change('void terminate()\n        {', r'''void terminate()
        {
            std::cerr<<"TC "<<tc_mode<<" "<<tc_n<<" "<<tc_hit<<" "<<tc_use<<" "<<tc_changed<<" "<<tc_full<<"\n";''')
p.write_text(s)
PY
c++ -std=c++17 -O3 cond_branch_predictor_interface.cc lib/libcbp.a -lz -o measure
c++ -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=all cond_branch_predictor_interface.cc lib/libcbp.a -lz -o sanitize
