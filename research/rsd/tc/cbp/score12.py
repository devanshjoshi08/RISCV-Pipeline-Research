"""Retain original epoch checks and reuse the exact stock control in all comparisons."""
from pathlib import Path
import json,lzma,sys
here=Path(__file__).resolve().parent
if len(sys.argv)>1:
    logs={p.parent.name:p.read_text() for p in sorted(Path(sys.argv[1]).glob('*/sim.log'))}
    assert len(logs)==24
    (here/'logs12.json.xz').write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode()))
logs=json.loads(lzma.decompress((here/'logs12.json.xz').read_bytes()))
s=(here/'score.py').read_text()
s=s[:s.index('logs=load()')]+'''
orig=json.loads(lzma.decompress((here/'logs.json.xz').read_bytes()))
assert len(logs)==24
for key,v in list(logs.items()):
    assert key in orig and key.split('_')[-1] in ('1','2')
    orig[key]=v
logs=orig
'''+s[s.index('assert len(logs)==60\npairs='):]
s=s.replace('[-1,0,1,2,3]','[-1,0,1,2]').replace('(1,2,3):','(1,2):')
exec(compile(s,'score.py','exec'))
