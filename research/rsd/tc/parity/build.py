from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[2]
tmp=Path(sys.argv[1]).resolve()
tmp.mkdir()
subprocess.run([sys.executable,'-B',root/'e28/generate.py',tmp/'capacity.hpp'],check=True)
mode=sys.argv[2] if len(sys.argv)>2 else 'parity'
assert mode in ('parity','rewire','wire6','mix5')
salt='(U32(__builtin_parity((h>>22)&127)) << 7)' if mode=='parity' else (
    '((h&0x3301u) ^ ((h&1u)<<2) ^ ((h&0x300u)>>5) ^ ((h&0x3000u)>>7))')
if mode=='wire6':
    salt='('+salt+' ^ ((h>>14)&1u) ^ ((h>>7)&128u))'
if mode=='mix5':
    salt='((h&0x3300u) ^ ((h&0x300u)>>5) ^ ((h&0x3000u)>>7) ^ ((h>>21)&128u))'
for path in (tmp/'capacity.hpp',root/'compact/tage.hpp'):
    src=path.read_text()
    tag='const U32 high ='
    assert src.count(tag)==1
    src=src.replace('const U32 folded =','U32 folded =').replace(tag,
        'if constexpr(L==30) folded ^= '+salt+';\n        '+tag)
    (tmp/path.name).write_text(src)
for file in ['sweep','collision','test']:
    folder='rotation' if file=='test' else 'diagnostic'
    src=(root/'tc'/folder/(file+'.cpp')).read_text()
    src=src.replace('../../compact/tage.hpp','tage.hpp').replace('for(U r=0;r<8;r++)','for(U r=0;r<1;r++)')
    src=src.replace('(h ^ (h>>14) ^ (h>>28))','(h ^ (h>>14) ^ (h>>28) ^ '+salt.replace('U32','unsigned')+')')
    target=tmp/(file+'.cpp')
    target.write_text(src)
    subprocess.run(['c++','-I',root/'tc'/folder,'-O3','-std=c++17','-Wall','-Wextra','-Werror',target,'-o',tmp/file],check=True)
