"""Compare native and remapped calendars at exactly the same selected ordinals."""
import csv, io, json, lzma, re, sys
from collections import Counter
from pathlib import Path

assert __debug__
d = Path(__file__).resolve().parent
root = d.parents[1]
archive = d/'evidence.json.xz'
write = sys.argv[1:2]==['--write']
def load(f):
    return json.loads(lzma.decompress(f.read_bytes()))
def retain(name,rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    if write:
        (d/name).write_text(buf.getvalue())
    else:
        assert (d/name).read_text()==buf.getvalue()
def parse(log):
    assert 'Read 2400000 instrs' in log
    match, = re.findall(r'^FILTER ([0-9 ]+)$',log,re.M)
    lines = log.split('EPOCH       Instr')[1].splitlines()[1:8]
    e = [tuple(int(line.split()[k]) for k in (0,1,2,4,5,10)) for line in lines]
    assert [z[:2] for z in e] == [(i,400000 if i<6 else 0) for i in range(7)]
    return tuple(map(int,match.split())), e

native, masks = load(root/'horizon/cost/equal/evidence.json.xz')
if write:
    folder = Path(sys.argv[2])
    fixed = {p.parent.name:p.read_text() for p in folder.glob('*/sim.log')}
    meta = json.loads((folder/'meta.json').read_text())
else:
    fixed,meta = load(archive)
assert len(native)==24 and native.keys()==fixed.keys()
assert len(masks)==12 and masks.keys()==meta['inputs'].keys()
assert meta['before']=='7a45447d9724fa327cdaac9788937907c94f221e4c86edba321befabb6614356'
assert meta['after']=='9e45f4c20f2af7747d9531484c9abdae26c0690c8bc3181d6c049d1c5e7fd66d'
assert meta['bp']=='02564510d6d53ead24d10d2448705db0fef09109a438ecf66dc23bf9f93a54b5'
runs = []
for key,(_,schedule,code) in sorted(masks.items()):
    c,g = key.split('_')
    manifest = root/('cbp-time/windows.csv' if c=='a' else 'cbp-later/inputs.csv')
    ref = next(r for r in csv.DictReader(manifest.open()) if r['group']==g)
    assert meta['inputs'][key] == [ref['record_sha256'],schedule]
    flags = bytes.fromhex(code)
    baseline = None
    for calendar,log in [('native',native),('remapped',fixed)]:
        warm = None
        counts = []
        for mode,policy in [(1,'count'),(2,'cost')]:
            hist,e = parse(log[key+'_'+str(mode)])
            if warm is None: warm = e[0]
            if baseline is None: baseline = [z[3] for z in e]
            assert warm == e[0] and [z[3] for z in e]==baseline
            assert sum(baseline)==len(flags) and not any(flags[:warm[3]])
            chosen = sum(bool((v>>2)&mode) for v in flags)
            assert hist[:3] == (mode,len(flags),chosen) and 0<=hist[3]<=chosen
            counts.append(chosen)
            cycles,branches,misses,wrong_path = map(sum,zip(*(z[2:] for z in e[1:])))
            runs.append(dict(window=c,category=g,calendar=calendar,policy=policy,selected=chosen,
                             forced=hist[3],cycles=cycles,branches=branches,misses=misses,
                             wrong_path=wrong_path,tail=e[-1][2]))
        assert counts[0]==counts[1]
        if g=='fp':
            assert all((v>>2) in (0,3) for v in flags)
            assert parse(log[key+'_1'])[1]==parse(log[key+'_2'])[1]
assert len(runs)==48
summary = []
categories = sorted({r['category'] for r in runs})
for calendar in ['native','remapped']:
    for group in categories+['a','b','a_no_web','b_no_web','all','without_web']:
        bins = {'count':Counter(), 'cost':Counter()}
        for r in runs:
            c,g = r['window'],r['category']
            groups = [c,g,'all']+([c+'_no_web','without_web'] if g!='web' else [])
            if r['calendar']==calendar and group in groups:
                bins[r['policy']].update({k:v for k,v in r.items() if isinstance(v,int)})
        a,b = bins.values()
        assert a['selected']==b['selected'] and a['branches']==b['branches']
        change = b['cycles']-a['cycles']
        summary.append(dict(calendar=calendar,group=group,selected=a['selected'],
          count_cycles=a['cycles'],cost_cycles=b['cycles'],delta=change,
          percent=round(change*100/a['cycles'],5),passing=int(-400*change>=a['cycles']),
          count_misses=a['misses'],cost_misses=b['misses'],extra_misses=b['misses']-a['misses'],
          count_forced=a['forced'],cost_forced=b['forced'],without_tail=change+a['tail']-b['tail']))
    passed = sum(v['passing'] for v in summary if v['calendar']==calendar and v['group'] in categories)
    gate = passed>=4 and all(v['passing'] for v in summary[-2:])
    print(calendar,passed,'categories pass, gate',gate)
old = {r['group']:r for r in csv.DictReader((root/'horizon/cost/equal/summary.csv').open())}
for r in summary:
    if r['calendar']=='native' and r['group'] in old:
        assert all(str(v)==old[r['group']][k] for k,v in r.items() if k in old[r['group']])
retain('runs.csv',runs)
retain('summary.csv',summary)
if write:
    archive.write_bytes(lzma.compress(json.dumps([fixed,meta],sort_keys=True).encode()))
