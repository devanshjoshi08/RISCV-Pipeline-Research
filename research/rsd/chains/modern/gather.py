"""Rebuild per-predictor evidence against the matching reference windows."""
import csv,sys,tempfile,subprocess,hashlib,json,lzma
from pathlib import Path
d=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
names=['small','large','pip','key','base','both','retire','mpp']
assert __debug__
with tempfile.TemporaryDirectory() as temp:
    exe=Path(temp)/'pair'
    subprocess.run(['c++','-O3','-std=c++17','-Wall','-Wextra','-Werror',d/'pair.cc','-o',exe],check=True)
    for name in sys.argv[2:] or names:
        assert name in names
        data={}
        for p,letter in [('pilot2','A'),('reserved2','B')]:
            for r in csv.DictReader((d.parent/p/'runs.csv').open()):
                w=r['window']
                ref=root/p/w/'timing.bin'
                loc=ref.parent if name=='small' else root/'modern'/(name+letter)/w
                assert hashlib.sha256(ref.read_bytes()).hexdigest()==r['sha256']
                log=(loc/'sim.log').read_text()
                assert 'Read 2400000 instrs' in log
                with (loc/'timing.bin').open('rb') as f:
                    result=subprocess.run([exe,ref],stdin=f,capture_output=True,text=True,check=True)
                data[w]=dict(log=log,sha=hashlib.sha256((loc/'timing.bin').read_bytes()).hexdigest(),
                             control=result.stderr,misses=result.stdout)
        (d/(name+'.json.xz')).write_bytes(lzma.compress(json.dumps(data,sort_keys=True).encode(),preset=2))
        print('Archived',name,flush=True)
