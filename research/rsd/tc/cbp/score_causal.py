"""Run the same epoch parser, with added checks for the causal IMLI sensitivity."""
from pathlib import Path
import json,lzma,sys
here=Path(__file__).resolve().parent
if len(sys.argv)>1:
    logs={p.parent.name:p.read_text() for p in sorted(Path(sys.argv[1]).glob('*/sim.log'))}
    assert len(logs)==36
    (here/'causal.json.xz').write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode()))
logs=json.loads(lzma.decompress((here/'causal.json.xz').read_bytes()))
s=(here/'score.py').read_text()
s=s[:s.index('logs=load()')]+s[s.index('assert len(logs)==60\npairs='):]
s=s.replace('len(logs)==60','len(logs)==36').replace('[-1,0,1,2,3]','[0,1,2]').replace('(1,2,3):','(1,2):')
s=s.replace('            if m==-1:stock=ep\n            if m==0:assert ep==stock,(grp,g)', '''            assert "CAUSAL " in logs[f'{grp}_{g}_{m}']''')
exec(compile(s,'score.py','exec'))
