"""Apply a local assertion-heavy static checkpoint readout to the pinned reference."""
from hashlib import sha256
from pathlib import Path

source=Path('stock.h')
assert sha256(source.read_bytes()).hexdigest()=='38d6ac9cfac2483a83275f2fb295ad7b7a9f2d0efc3bcf787ecb0bf904037da6'
s=source.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace('int predictorsize ()','#include "readout.hpp"\nint predictorsize ()')
replace('void terminate()\n        {','void terminate()\n        {\n            tap37::finish();')
replace('void Tagepred (UINT64 PC, const cbp_hist_t& hist_to_use)',
        'void Tagepred (UINT64 PC, const cbp_hist_t& hist_to_use, bool live)')
replace('Tagepred (PC, hist_to_use);','Tagepred (PC, hist_to_use, pred_time_predict);')
anchor='                GTAG[i + 1] = GTAG[i];'
replace(anchor,'''                if (i==11) {
                    using namespace tap37;
                    const auto& h=hist_to_use;
                    uint64_t x=word(h);
                    unsigned byte=mask(x);
                    assert(byte==reference_mask(x));
                    const uint64_t delta=uint64_t(byte)<<24;
                    const unsigned di=fold(delta,10), dt=fold(delta,8)^(fold(delta,7)<<1);
                    for (int k=11;k<=12;++k) {
                        assert(NOSKIP[k] && m[k]==37 && TB[k]==8 && logg[k]==10);
                        assert(h.ch_i[k].OLENGTH==37 && h.ch_i[k].CLENGTH==10);
                        assert(h.ch_t[0][k].CLENGTH==8 && h.ch_t[1][k].CLENGTH==7);
                        assert(h.ch_i[k].comp==direct(x,10));
                        assert(h.ch_t[0][k].comp==direct(x,8));
                        assert(h.ch_t[1][k].comp==direct(x,7));
                    }
                    GI[i]^=di;
                    GTAG[i]^=dt;
                    const uint64_t y=x^delta;
                    const unsigned pc=unsigned(PC);
                    const unsigned path=F(h.phist,PHISTWIDTH,11);
                    assert(PHISTWIDTH<=37);
                    assert(unsigned(GI[i])==((pc^(pc>>2)^path^direct(y,10))&1023u));
                    assert(GTAG[i]==((pc^direct(y,8)^(direct(y,7)<<1))&255u));
                    (live?current:saved).sample(byte,di,dt);
                }
'''+anchor)
anchor='                GI[i + 1] = GI[i] ^ (GTAG[i] & ((1 << LOGG) - 1));'
replace(anchor,anchor+'''
                if (i==11) {
                    assert(GTAG[12]==GTAG[11]);
                    assert(GI[12]==(GI[11]^int(GTAG[11])));
                }''')
assert s.count('hist_to_use.GHIST, Gm, GGEHL, GNB, LOGGNB, WG')==2
Path('cbp2016_tage_sc_l.h').write_text(s)
