"""Build the self-contained application comparison viewer from checked tables."""
from pathlib import Path
import sys,json,csv
here=Path(__file__).resolve().parent
root=here.parent
def collect(files):
    p={}
    for file in files:
        with (root/file).open() as f:
            for r in csv.DictReader(f):
                rows=p.setdefault(r['program'],{})
                assert r['mode'] not in rows
                rows[r['mode']]=[int(r[k]) for k in ('cycles','errors','retired','memory','first')]
    assert all(len({d[2] for d in t.values()})==1 for t in p.values())
    return p
allrows={
    'earlier':collect(['core/results.csv','loop/guard_results.csv','quant/old45_results.csv','exits/old45_results.csv','threshold/old45_results.csv','spread/old45_results.csv','tag/old45_results.csv']),
    'nine':collect(['validation/results.csv','quant/new9_results.csv','exits/new9_results.csv','threshold/new9_results.csv','spread/new9_results.csv','tag/new9_results.csv']),
    'data':collect(['perturb/data_results.csv','quant/data_results.csv']),
    'tag45':collect(['rotate/old45_results.csv']),
    'tag9':collect(['rotate/new9_results.csv'])}
allrows['fresh']=collect(['blind/results.csv','exits/confirmation_results.csv','threshold/confirmation_results.csv','spread/confirmation_results.csv','tag/confirmation_results.csv'])
assert len(allrows['fresh'])==8
assert [len(t) for t in list(allrows.values())[:5]]==[45,9,13,45,9]
for key,matrix in allrows.items():
    assert all(set(p)==set(next(iter(matrix.values()))) for p in matrix.values())
    assert all(len(p)==(6 if key.startswith('tag') else 8 if key=='data' else 26) for p in matrix.values())
data=json.dumps(allrows,sort_keys=True,separators=(',',':'))
assert '</' not in data
print((here/'page.template').read_text().replace('/*PAYLOAD*/',data),end='')
