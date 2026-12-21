"""Offline recheck of retained direct-producer branch misses. No core build needed."""
import csv,lzma,hashlib,tarfile,re,sys,io
from collections import Counter,defaultdict
from pathlib import Path
d=Path(__file__).resolve().parent
src=d.parent/'load'
progs=['smaz','quadsort','tinyregex']
modes=['all','full','direct128lag64','value','value128lag64']
ref={(r['program'],r['mode']):r for r in csv.DictReader((src/'programs.csv').open())}
with tarfile.open(src/'captures.tar.xz','r:xz') as t:
    logs={f.name[:-4]:t.extractfile(f).read() for f in t if f.name[:-4] in progs}
miss={p:{(int(n)+1,int(pc),int(rt)) for n,pc,rt in re.findall(rb'^MISS (\d+) (\d+) (\d+)$',b,re.M)} for p,b in logs.items()}
raw=lzma.open(d/'events.csv.xz','rb').read()
assert hashlib.sha256(raw).hexdigest()=='e7c5028f774f1bf61900475adf306d97accfffa9f818275f80c9338bf8c07ce5'
cache=defaultdict(list)
for row in csv.DictReader(io.StringIO(raw.decode())):
    p=row.pop('program')
    r={k:int(v) for k,v in row.items()}
    n=r['n']
    assert p in progs and (n,r['pc'],r['ret']) in miss[p] and 1<=n-r['load']<=32
    assert not cache[p] or cache[p][-1]['n']<n
    assert r['other']<=r['ex']
    assert 0<r['ag']<=r['sel']==r['wb']-1<r['ex']<r['ret']
    assert r['wb']<=r['load_ret']<=r['ret'] and 0<r['rn']<r['ex']
    for mode in modes[1:]:
        t=r[mode+'_ret']
        assert bool(t)==bool(r[mode]) and t<=r['ret']
        assert not r[mode] or n-r[mode]>=(64 if mode.endswith('64') else 1)
    assert not r['full'] or r['value']
    cache[p].append(r)
out=io.StringIO()
w=csv.writer(out,lineterminator='\n')
w.writerow(['program','mode','count','other_after_ag','train_after_ag','rn_after_ag','load_ret_after_ex','sel_eq_ag_plus_one','raw_wb_eq_ex_minus_one','raw_ag_eq_ex_minus_three']+[f'{key}_ge{i}' for key in ['address','address_rename','ready','select','write','ret_minus_ex','select_minus_ready'] for i in range(1,5)])
for p in progs:
    assert len(cache[p])==int(ref[p,'full']['eligible_errors'])
    for m in modes:
        rows=[r for r in cache[p] if m=='all' or r[m]]
        if m!='all':assert len(rows)==int(ref[p,m]['saved'])
        c=Counter()
        for r in rows:
            a,b,o,e=r['ag'],r['rn'],r['other'],r['ex']
            prev=0 if m=='all' else r[m+'_ret']
            ready=max(a,b,o,prev)
            sel=max(r['sel'],b,o)
            wb=max(r['wb'],b,o)
            c['other']+=o>a
            c['train']+=prev>a
            c['rename']+=b>a
            c['late']+=r['load_ret']>e
            c['sel1']+=r['sel']==a+1
            c['wb1']+=r['wb']==e-1
            c['ag3']+=a==e-3
            for j,gap in enumerate([e-a,e-max(a,b),e-ready,e-sel,e-wb,r['ret']-e,sel-ready]):
                for i in range(1,5):c[j,i]+=gap>=i
        w.writerow([p,m,len(rows),c['other'],c['train'],c['rename'],c['late'],c['sel1'],c['wb1'],c['ag3']]+[c[j,i] for j in range(7) for i in range(1,5)])
dest=d/'summary.csv'
if sys.argv[1:]==['--write']:dest.write_text(out.getvalue())
assert dest.read_text()==out.getvalue()
print('PASS',sum(map(len,cache.values())),'direct misses, 15 timing rows')
