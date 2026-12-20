"""Generate a length-parametric C++ model from the fixed predictor in scratch."""
from pathlib import Path
import sys

source = Path(__file__).resolve().parents[1]/'compact/tage.hpp'
s = source.read_text().replace('RSD_COMPACT_TAGE_HPP', 'RSD_VARIABLE_TAGE_HPP')

def swap(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)

swap('struct CompactTage {', '''template<unsigned N,unsigned L0,unsigned L1,unsigned L2,unsigned L3>
struct VaryTage {
    static_assert(N==512 || N==256);
    static_assert(0<L0 && L0<L1 && L1<L2 && L2<L3 && L3<=64);''')
swap('CompactTage() {', 'VaryTage() {')
swap('std::array<U8,512> base;', 'std::array<U8,N> base;')
swap('512*2 +', 'N*2 +')
swap('== 4096,', '== (N==512 ? 4096 : 3584),')
swap(' & 511u;', ' & (N-1);')
swap('makeKey(U32 word, U32 h)', 'makeKey(U32 word, std::uint64_t h)')
swap('''        h &= (1u << L)-1;
        const U32 folded = h ^ (h >> width) ^ (h >> (2*width));''',
     '''        if constexpr (L<64) h &= (std::uint64_t{1} << L)-1;
        U32 folded = 0;
        for (unsigned i=0; i<L; i+=width) folded ^= U32(h>>i);''')
swap('const U32 w = pc >> 2, h = U32(history);',
     'const U32 w = pc >> 2; const auto h = history;')
for bank, length in enumerate([2,5,12,30]):
    swap(f'makeKey<{bank},{length:2},', f'makeKey<{bank},L{bank},')
Path(sys.argv[1]).write_text(s)
