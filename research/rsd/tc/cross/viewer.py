"""Self-contained evidence viewer. All data come from independently checked tables."""
import json,csv
from pathlib import Path
p=Path(__file__).resolve().parent
data={}
for r in csv.DictReader((p/'route/results.csv').open()):
    one=data.setdefault(r['group'],{}).setdefault(r['program'],{})
    assert r['mode'] not in one
    one[r['mode']]=[int(r[k]) for k in ['cycles','errors','redirects']]
assert sum(len(g) for g in data.values())==68
assert all(len(t)==11 for g in data.values() for t in g.values())
delay={}
for r in csv.DictReader((p/'timing.csv').open()):
    t=delay.setdefault(r['seed'],{})
    for m,k in [('exit','raw_ps'),(r['mode'],'variant_ps')]:
        assert t.setdefault(m,float(r[k]))==float(r[k])
assert len(delay)==3 and all(len(x)==4 for x in delay.values())
payload=json.dumps([data,delay],separators=(',',':'),sort_keys=True,allow_nan=False)
assert '<' not in payload
print((p/'view.in').read_text().replace('@PAYLOAD@',payload),end='')
