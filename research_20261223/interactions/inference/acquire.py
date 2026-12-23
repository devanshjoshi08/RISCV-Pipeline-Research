"""Fetch and verify a minimal pinned XNNPACK assembly source set. No third-party code is tracked."""
import base64,csv,hashlib,pathlib,subprocess,sys
P=pathlib.Path
commit='a8d4bb35c3107d4e97b7a75574e49f7581ce3033'
base=f'https://chromium.googlesource.com/external/github.com/google/XNNPACK/%2B/{commit}/'
def fetch(path):
    url=base+path+'?format=TEXT'
    p=P('src')/path.removeprefix('src/')
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():
        data=base64.b64decode(subprocess.check_output(['curl','--max-time','25','--retry','2','-fsSL',url]))
        if not data:raise RuntimeError(path)
        p.write_bytes(data)
    return path,str(p),hashlib.sha256(p.read_bytes()).hexdigest()
paths=['LICENSE','src/xnnpack/assembly.h']+['src/f32-gemm/gen/f32-gemm-'+tag+'.S' for tag in (
    '1x8-minmax-asm-aarch64-neonfma-cortex-a75',
    '4x8-minmax-asm-aarch64-neonfma-cortex-a75',
    '6x8-minmax-asm-aarch64-neonfma-cortex-a75',
    '4x16-minmax-asm-aarch64-neonfma-ld128',
    '1x16-minmax-asm-aarch64-neonfma-ld128')]
entries=[fetch(p) for p in paths]
if '--manifest' in sys.argv:
    with open('xnnpack.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(('path','local','sha256'));w.writerows(entries)
else:
    assert list(map(tuple,list(csv.reader(open('xnnpack.csv')))[1:]))==entries
