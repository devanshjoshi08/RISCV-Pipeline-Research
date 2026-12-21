"""Prepare a new predictor-only copy with explicit shift semantics, retaining the external library."""
from pathlib import Path
import hashlib, shutil, sys

def change(f, old, new):
    text=f.read_text()
    assert text.count(old)==1, (f,old)
    f.write_text(text.replace(old,new))

def stage(src,dst,mode):
    assert mode in ('modulo','zero','count','native')
    dst.mkdir()
    (dst/'lib').symlink_to(src/'lib',target_is_directory=True)
    for p in src.iterdir():
        if p.is_file() and (p.suffix in ('.cc','.h') or p.name=='LICENCE'):
            shutil.copy2(p,dst/p.name)
    shutil.copytree(src/'idioms',dst/'idioms')
    h=dst/'idioms/perceptron.h'
    t=dst/'cbp2016_tage_sc_l.h'
    assert hashlib.sha256(h.read_bytes()).hexdigest()=='47f6ffc6c49500d2f75fa1186e35e588ba55fbe7c5b52ed895177a8e748d4f39'
    assert hashlib.sha256(t.read_bytes()).hexdigest()=='b8282f6765bdd7d608ef64e1767895765a00a72725d8f9a28dc2f926c1af8868'
    if mode=='native':
        return
    shift='(PC >> (abs (logg[bank] - bank) + 1))'
    idx='size_t idx = PC_HASH(pc) % N;'
    if mode=='count':
        # Instrument the executed operators, retaining the expressions themselves.
        change(h,idx,idx+'''
        static struct Track {
            unsigned long long bins[40]{};
            ~Track(){ for (unsigned j=0;j<40;++j) fprintf(stderr,"ACY %u %llu\\n",j,bins[j]); }
        } tally;
        if (N!=40||idx>=40) std::abort();
        ++tally.bins[idx];''')
        line='index = PC ^ '+shift
        change(t,line,'''static struct Track {
                unsigned long long bins[49]{};
                ~Track(){ for (unsigned j=1;j<=48;++j) if(bins[j]) fprintf(stderr,"TAGE %u %llu\\n",j,bins[j]); }
            } tally;
            if(bank<1||bank>48||logg[bank]!=10) std::abort();
            ++tally.bins[bank];
            '''+line)
        return
    change(h,idx,'if (!N || N > 64) std::abort();\n        '+idx)
    change(h,'size_t mask = ~(1 << idx);','uint64_t mask = ~(uint64_t{1} << idx);')
    change(h,'mask = (taken << idx);','mask = (uint64_t{taken} << idx);')
    if mode=='modulo':
        change(t,shift,'(PC >> ((abs (logg[bank] - bank) + 1) & 31))')
    else:
        # Preserve the existing unsigned-int PC truncation and define out-of-range bits as zero.
        change(t,shift,'(uint64_t{PC} >> (abs (logg[bank] - bank) + 1))')

if __name__=='__main__':
    assert __debug__
    stage(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3])
