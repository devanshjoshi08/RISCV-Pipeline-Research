"""Independently check archived retirement sites and compute paired application influences."""
import argparse
import csv
from itertools import combinations
import math
from pathlib import Path
import re
import statistics
import sys
import tarfile

if not __debug__:
    raise RuntimeError("Enable assertions")
ROOT = Path(__file__).resolve().parent.parent
LIBS = ('inih', 'nanoprintf', 'utf8', 'heatshrink', 'cobs', 'minmea', 'cmp')
DSP = ('fft', 'iir')
PROGRAMS = LIBS + DSP
ARMS = ('raw', 'long', 'projection', 'joint')
GUARD = ('base', 'baseJ', 'exit', 'exitJ', 'both', 'bothJ')
COMPARE = [('joint','raw'), ('bothJ','both'), ('joint','both'), ('long','raw'),
           ('projection','raw'), ('joint','long'), ('joint','projection'),
           ('base','raw'), ('baseJ','joint'), ('baseJ','base'),
           ('both','raw'), ('exit','raw'), ('both','base'), ('exit','base'),
           ('both','exit'), ('joint','exit'), ('exitJ','exit'), ('bothJ','joint'),
           ('exitJ','joint'), ('bothJ','exitJ'), ('bothJ','raw'), ('exitJ','raw')]
OBS = 'cycles first retired count cond errors targets redirects memory ordering branch'.split()


def table(file):
    with (ROOT/'newapps'/(file+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def per_program(file):
    rows = table(file)
    by_program = {r['program']:r for r in rows}
    assert len(by_program) == len(rows)
    return by_program


def verify_refs():
    m, u, a, t = map(per_program, ('manifest','unicorn','audit','attempts'))
    assert set(m) == set(u) == set(a) == set(PROGRAMS)
    assert set(t) == set(m) | {'filterbank'} and t['filterbank']['status']=='over_2M'
    refs = {p:{} for p in PROGRAMS}
    for r in table('sites'):
        p, pc, w = r['program'], int(r['pc']), int(r['word'],16)
        assert pc not in refs[p] and 4096 <= pc < 65536 and pc % 4 == 0
        assert w & 127 == 0x63 and (w >> 12 & 7) not in (2,3)
        offset = ((w >> 31) * -4096 + ((w >> 7)&1)*2048 + ((w >> 25)&63)*32
                  + ((w >> 8)&15)*2)
        assert pc+offset == int(r['target']) and offset != 4
        count, taken = int(r['count']), int(r['taken'])
        assert 0 <= taken <= count and count > 0
        refs[p][pc] = (count,taken,pc+offset,w)
    for p in PROGRAMS:
        assert m[p]['group']=='newapps' and m[p]['traps']==m[p]['never_written_bytes_read']=='0'
        assert t[p]['status']=='pass' and t[p]['fault_a0']!=t[p]['clean_a0']=='600d0001'
        assert m[p]['instructions']==t[p]['instructions']
        assert all(u[p][field]==m[p][field] for field in ('instructions','conditional','jal_before_goal','jalr_before_goal'))
        assert sum(v[0] for v in refs[p].values()) == int(m[p]['conditional'])
        assert sum(v[1] for v in refs[p].values()) == int(u[p]['taken'])
        assert len(refs[p]) == int(a[p]['sites'])
    return refs, m


def logs(scratch, control):
    packs = [('native','anchors',('native',)), ('sim','grid',ARMS)]
    if not control:
        packs.append(('guard','guard',GUARD))
    for archive, folder, modes in packs:
        wanted = {f'{p}_{m}.log':(p,m) for p in PROGRAMS for m in modes}
        if scratch:
            files = {f.name:f for f in (scratch/folder).glob('*.log')}
            assert files.keys()==wanted.keys()
            for f in files:
                yield wanted.pop(f), files[f].read_bytes()
        else:
            with tarfile.open(ROOT/'validation'/(archive+'.tar.xz'),'r|xz') as ar:
                for member in ar:
                    assert member.isfile() and 0 < member.size < (1<<25)
                    yield wanted.pop(member.name), ar.extractfile(member).read()
        assert not wanted


def parse(buf, p, mode, ref, meta):
    assert buf.endswith(b'\n')
    if mode in GUARD:
        rule = GUARD.index(mode)//2
        head, buf = buf.split(b'\n',1)
        assert head == f'TRIP {rule}'.encode()
    if mode != 'native':
        flags = (int(mode in ('long','joint') or mode.endswith('J')),int(mode=='projection'),
                 int(mode in ('projection','joint') or mode.endswith('J')))
        for text, bit in zip(('TC_HISTORY W=64 K=56 P=12','TC_LOCAL cap=63','TC_SHORT W=32 K=24 P=12'),flags):
            head, buf = buf.split(b'\n',1)
            assert head == f'{text} enabled={bit}'.encode()
    saved = buf
    prefix, mark, buf = buf.partition(b'TC_CHECK ')
    assert mark and (mode in GUARD or not prefix)
    good = bad = drops = 0
    for line in prefix.splitlines():
        if line == b'AUDIT FIFO':
            drops += 1
            continue
        item = re.fullmatch(rb'OVERRIDE ([a-f0-9]{8}) ([01]) ([01]) ([01])', line)
        assert item and rule in (1,2)
        fetch, before, after, actual = item.groups()
        assert 0 < int(fetch,16) < (1<<15) and before != after
        good += after==actual
        bad += before==actual
    first, *body, final = buf.decode('ascii').splitlines()
    label, *pairs = final.split()
    assert label=='OBS' and len(pairs)==len(OBS)
    out = {}
    for key, pair in zip(OBS,pairs):
        assert re.fullmatch(key+'=[0-9]+',pair)
        out[key]=int(pair.split('=')[1])
    assert first == 'retired={retired} cond={cond} errors={errors} done=1'.format(**out)
    assert out['retired']==out['count']==int(meta['instructions'])
    assert 0 < out['first'] <= out['cycles'] <= 10_000_000
    assert out['cond']==int(meta['conditional'])
    assert max(out['branch'],out['ordering'],out['memory'])<=out['redirects']
    pc_errors = {}
    targets = 0
    for line in body:
        match=re.fullmatch(r'SITE (\d+) (\d+) (\d+) (\d+) (\d+)',line)
        assert match
        pc,n,t,e,z=map(int,match.groups())
        assert pc not in pc_errors and (n,t)==ref[pc][:2],(p,mode,pc)
        assert z<=t and e+z<=n
        pc_errors[pc]=e
        targets += z
    assert pc_errors.keys()==ref.keys()
    assert sum(pc_errors.values())==out['errors'] and targets==out['targets']
    out.update(corrected=good,introduced=bad,fifo_drops=drops)
    return out,pc_errors,saved


def gm(ratios):
    return 100*(math.prod(ratios)**(1/len(ratios))-1)


def contrast(data, refs, m, base):
    apps = {}
    deltas = {}
    for p in PROGRAMS:
        x, a, _ = data[p,m]
        y, b, _ = data[p,base]
        changes = {pc:a[pc]-b[pc] for pc in refs[p]}
        assert sum(changes.values())==x['errors']-y['errors']
        deltas.update({(p,pc):delta for pc,delta in changes.items()})
        peak = min(changes,key=lambda k:(-abs(changes[k]),k))
        apps[p] = dict(candidate=m,base=base,program=p,cycles=x['cycles'],base_cycles=y['cycles'],
                       cycle_delta=x['cycles']-y['cycles'],pct=100*(x['cycles']/y['cycles']-1),
                       errors=x['errors'],base_errors=y['errors'],error_delta=sum(changes.values()),
                       saved=-sum(min(0,v) for v in changes.values()),added=sum(max(0,v) for v in changes.values()),
                       largest_pc=peak if changes[peak] else '',largest_delta=changes[peak],
                       residual=sum(changes.values())-changes[peak],
                       **{f+'_delta':x[f]-y[f] for f in ('targets','redirects','memory','ordering','branch')},
                       **{f:x[f] for f in ('corrected','introduced','fifo_drops')})
    def paired(keep=PROGRAMS,adj=False):
        def cycles(p,k):
            r=data[p,k][0]
            return r['cycles']-(r['first']-1 if adj else 0)
        return gm([cycles(p,m)/cycles(p,base) for p in keep])
    def leave(group):
        return paired([p for p in PROGRAMS if p not in group])
    for p,r in apps.items():
        r['omit_pct']=leave((p,))
        r['omit_errors']=sum(v['error_delta'] for k,v in apps.items() if k!=p)
    single=[r['omit_pct'] for r in apps.values()]
    pairs=[leave(t) for t in combinations(PROGRAMS,2)]
    site=max(deltas,key=lambda k:abs(deltas[k]))
    diff=sum(deltas.values())
    summary=dict(candidate=m,base=base,pct=paired(),ex_startup=paired(adj=True),
                 median=statistics.median(r['pct'] for r in apps.values()),
                 lower=sum(r['cycle_delta']<0 for r in apps.values()),
                 higher=sum(r['cycle_delta']>0 for r in apps.values()),
                 min1=min(single),max1=max(single),min2=min(pairs),max2=max(pairs),
                 library7=paired(LIBS),dsp2=paired(DSP),
                 delta_cycles=sum(r['cycle_delta'] for r in apps.values()),delta_errors=diff,
                 sites_lower=sum(v<0 for v in deltas.values()),sites_higher=sum(v>0 for v in deltas.values()),
                 gross_saved=-sum(min(0,v) for v in deltas.values()),gross_added=sum(max(0,v) for v in deltas.values()),
                 largest_app=site[0],largest_pc=site[1],largest_delta=deltas[site],residual=diff-deltas[site])
    return summary, list(apps.values())


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table',choices=('sites','influence','report'))
    ap.add_argument('--scratch',type=Path,help='path containing anchors, grid and guard')
    ap.add_argument('--ordinary',action='store_true',help='check only native plus ordinary builds')
    args=ap.parse_args()
    refs,meta=verify_refs()
    data={}
    for (p,m),buf in logs(args.scratch,args.ordinary):
        assert (p,m) not in data
        data[p,m]=parse(buf,p,m,refs[p],meta[p])
    arms=ARMS if args.ordinary else ARMS+GUARD
    assert len(data)==len(PROGRAMS)*(len(arms)+1)
    for p in PROGRAMS:
        assert data[p,'raw']==data[p,'native']
    print('Verified',len(data),'logs and',sum(map(len,refs.values())),'program-PC pairs',file=sys.stderr)
    rows=[]
    if args.table=='sites':
        for p in PROGRAMS:
            for pc,(n,t,target,word) in sorted(refs[p].items()):
                row=dict(program=p,pc=pc,word=f'{word:08x}',target=target,count=n,taken=t)
                row.update({m:data[p,m][1][pc] for m in arms})
                for m,b in COMPARE[:3]:
                    if m in arms and b in arms:
                        row[m+'_minus_'+b]=row[m]-row[b]
                rows.append(row)
    else:
        for m,b in COMPARE:
            if m in arms and b in arms:
                summary,apps=contrast(data,refs,m,b)
                rows.extend([summary] if args.table=='report' else apps)
    w=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:f'{v:.7f}' if type(v) is float else v for k,v in row.items()})


if __name__=='__main__':
    main()
