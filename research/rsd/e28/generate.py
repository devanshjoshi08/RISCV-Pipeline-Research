"""Change size and fold width in the frozen model. The 64-row version must reproduce E23."""
import sys
from pathlib import Path
src=(Path(__file__).resolve().parents[1]/'compact/tage.hpp').read_text()
def sub(old,new,count=1):
    global src
    assert src.count(old)==count,(old,src.count(old))
    src=src.replace(old,new)
sub('struct CompactTage {','''template<unsigned K, bool loop> struct CompactTage {
    static constexpr unsigned widthK = K;
    static constexpr unsigned rows=1u << K, bias=rows*8 - 256*loop;
    static_assert(6<=K && K<=8);''')
sub('age & 255u','age & ((1u<<(14-K))-1)')
sub('(age >> 8) & 63u','(age >> (14-K)) & (rows-1)')
sub('<U8,512>','<U8,bias>')
sub('bank[4][64]','bank[4][rows]')
sub('512*2 + 64*','bias*2 + 512*loop + rows*')
sub('== 4096','== 63*rows + 64')
sub('(h >> (2*width))','(std::uint64_t(h) >> (2*width))')
sub('width = 6+T','width = K+T')
sub('folded >> 6','folded >> K')
sub('high >> 6','high >> K')
sub('& 63u','& (rows-1)',2)
sub('idxHist >> 5','idxHist >> (K-1)')
sub('& 511u;','''& (8*rows-1);
        if (q.bimodal>=bias) q.bimodal-=bias;''')
Path(sys.argv[1]).write_text(src)
