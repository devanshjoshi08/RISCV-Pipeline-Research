"""Independent comparisons of remapped short-bank keys, using Python 3.10+."""
import argparse
import csv
import io
import itertools
import json
import math
from pathlib import Path
import re
import statistics
import tarfile

if not __debug__:
    raise SystemExit("Use Python with assertions enabled")

here=Path(__file__).resolve().parent
cross=here.parent
second=cross.parent/'second'
route=cross/'route'
window=cross/'window'
datasets={
    # image manifest, native logs, existing exit-only logs, anchor, size
    'old45':(second/'inputs',second/'core',second/'loop','edn_repeat.log',45),
    'new9':(second/'newapps',second/'validation',second/'validation','cobs_older.log',9),
    'eight':(second/'finalapps',second/'blind',second/'blind','rectpack_repeat.log',8),
    'long':(cross/'apps',window,None,'yxml_exit.log',6)
}
controls=('exit','older','repeat')
routes=('tag','row','two','placebo')
codes=dict(exit=0,repeat=1,older=2,tag=3,row=4,two=5,placebo=6)


def placement():
    # Remove the constant address contribution at fixed fetch address.
    def native(w,h,p=0):
        row=(p^(p>>8)^(p>>16)) & 255
        tag=p&511
        for j in range(w):
            bit=(h>>j)&1
            row^=bit<<(j%8)
            tag^=(bit^((h>>((j+1)%w))&1))<<(j%9)
        return row,tag
    def control(h,key):
        delta=(h^(h>>1))&1
        return (key[0]^(delta<<7),key[1]^(delta<<8))
    for w in (4,8,16):
        assigned={}
        support={}
        for h in range(1<<w):
            key=native(w,h)
            assert assigned.setdefault(key,control(h,key))==control(h,key)
            # x, 0..3 contain witnesses for every legal (equal,older_low_bit) pair per x.
            support.setdefault(key,set()).update((h==y,y&1) for y in (h,0,1,2,3))
        assert len(set(assigned.values()))==len(assigned)==1<<min(w,15)
        images=[{(r^(a<<7),t^(b<<8)) for r,t in assigned} for a,b in itertools.product(range(2),repeat=2)]
        assert len(set.union(*images))==4*len(assigned)
        assert {len(children) for children in support.values()}==({4} if w==16 else {3})
    r=native(16,0,0x800)
    a=native(16,0x40e,0x80a)
    b=native(16,0x58d,0x808)
    assert r==a==control(0x58d,b)==(8,0)
    assert b==control(0x40e,a)==(136,256)
    for h in (0x101,0x181):
        x=native(16,h)
        assert (x[0]==0)!=(control(h,x)[0]==0)
        assert x!=native(16,0) and control(h,x)!=native(16,0)
    print('All 65,808 short histories checked, including placebo split/merge examples.')


def archive(path,suffix='.log'):
    out={}
    with tarfile.open(path,'r|xz') as ar:
        for f in ar:
            if f.name.endswith(suffix):
                assert f.isfile() and f.name not in out and '/' not in f.name
                out[f.name]=ar.extractfile(f).read()
    return out


def decode(raw,mode,manifest,legacy=False):
    lines=raw.decode('ascii').splitlines()
    if mode!='native':
        headers=['TRIP 1','TC_HISTORY W=64 K=56 P=12 enabled=0','TC_LOCAL cap=63 enabled=0',
                 'TC_SHORT W=32 K=24 P=12 enabled=0']
        if not legacy:
            headers.extend([f'WINDOW {codes[mode]}','QUANT 0'])
        assert lines[:len(headers)]==headers
        del lines[:len(headers)]
    obs={}
    assert lines[-1].startswith('OBS cycles=')
    for kv in lines.pop().split()[1:]:
        k,v=kv.split('=')
        assert k not in obs
        obs[k]=int(v)
    assert list(obs)=='cycles first retired count cond errors targets redirects memory ordering branch'.split()
    assert obs['count']==obs['retired']==int(manifest['instructions'])
    assert obs['cond']==int(manifest['conditional'])
    assert 0<obs['first']<=obs['cycles']<=30000000
    sites={}
    overrides=dict(correct=0,incorrect=0,drops=0)
    verified=False
    for line in lines:
        if line.startswith('TC_CHECK '):
            assert not verified
            assert line=='TC_CHECK retired={retired} cond={cond} errors={errors} done=1'.format(**obs)
            verified=True
        elif verified:
            field,pc,n,t,e,b=line.split()
            pc,n,t,e,b=map(int,(pc,n,t,e,b))
            assert field=='SITE' and pc not in sites and 0<=b<=t<=n and 0<=e<=n-b
            sites[pc]=n,t,e,b
        elif line=='AUDIT FIFO':
            overrides['drops']+=1
        else:
            addr,original,issued,actual=re.fullmatch(r'OVERRIDE ([0-9a-f]{8}) ([01]) ([01]) ([01])',line).groups()
            assert 0<int(addr,16)<32768 and original!=issued
            overrides['correct' if issued==actual else 'incorrect']+=1
    assert verified
    for j,k in [(0,'cond'),(2,'errors'),(3,'targets')]:
        assert sum(values[j] for values in sites.values())==obs[k]
    return obs,sites,overrides


def dataset(group,anchors,scratch):
    app,nat,prev,anchor,size=datasets[group]
    with (app/'manifest.csv').open() as f:
        manifest={row['program']:row for row in csv.DictReader(f)}
    assert len(manifest)==size
    native=archive(nat/'native.tar.xz')
    previous=archive(window/(group+'.tar.xz'))
    assert previous[anchor]==anchors.pop(anchor)
    if prev:
        legacy=archive(prev/'guard.tar.xz','_exit.log')
        assert len(legacy)==size
        previous.update(legacy)
    assert (len(native),len(previous))==(size,size*(4 if prev else 6))
    if scratch:
        directory=scratch/group
        jobs={p.name:p.read_bytes() for p in directory.glob('*.log')}
        if len(jobs)!=size*4 or any(b'OBS cycles=' not in raw for raw in jobs.values()):
            print(group,'pending',sum(b'OBS cycles=' in raw for raw in jobs.values()),'/',size*4)
            return None
    else:
        jobs=archive(route/(group+'.tar.xz'))
    observations={}
    for p,setting in manifest.items():
        _,reference,_=decode(native.pop(f'{p}_native.log'),'native',setting)
        for m in controls+routes:
            source=jobs if m in routes else previous
            raw=source.pop(f'{p}_{m}.log')
            result=decode(raw,m,setting,m=='exit' and prev is not None)
            assert {pc:r[:2] for pc,r in reference.items()}=={pc:r[:2] for pc,r in result[1].items()}
            observations[p,m]=result
    assert not native and not jobs
    print(group,len(manifest)*4,'routes verified, drops',sum(r[2]['drops'] for r in observations.values()))
    return observations,sorted(manifest)


def pct(a,b,n=1):
    return 100*math.expm1(math.log(a/b)/n)


def comparisons(group,records,programs):
    pairs=[]
    joint=[]
    n=len(programs)
    # Products stay integral up through all strict win tests and rankings.
    columns={m:{p:records[p,m][0]['cycles'] for p in programs} for m in controls+routes}
    totals={m:math.prod(values.values()) for m,values in columns.items()}
    for m in routes:
        refs=controls if m=='placebo' else controls+('placebo',)
        for c in refs:
            obs=[(records[p,m][0],records[p,c][0]) for p in programs]
            percentages=[pct(a['cycles'],b['cycles']) for a,b in obs]
            site=[record[2]-records[p,c][1][pc][2] for p in programs for pc,record in records[p,m][1].items()]
            def adjusted(j):
                return math.prod(x[j]['cycles']-x[j]['first']+1 for x in obs)
            changes={k:sum(a[k]-b[k] for a,b in obs) for k in 'cycles errors targets redirects memory ordering branch'.split()}
            assert sum(site)==changes['errors']
            row=dict(group=group,mode=m,base=c,pct=pct(totals[m],totals[c],n),
                     no_startup_pct=pct(adjusted(0),adjusted(1),n),median_pct=statistics.median(percentages),
                     wins=sum(v<0 for v in percentages),ties=percentages.count(0),losses=sum(v>0 for v in percentages),
                     sites_better=sum(v<0 for v in site),sites_worse=sum(v>0 for v in site),
                     saved=-sum(min(v,0) for v in site),added=sum(max(v,0) for v in site),**changes)
            pairs.append(row)
        for r in range(3,len(refs)+1):
            against=refs[:r]
            individual=sum(columns[m][p]<min(columns[c][p] for c in against) for p in programs)
            for k in range(3):
                scores=[]
                for omit in itertools.combinations(programs,k):
                    def product(name):
                        return totals[name]//math.prod(columns[name][p] for p in omit)
                    # Largest candidate/control percentage equals the comparison
                    # against the smallest product over the same surviving programs.
                    denominator,closest=min((product(c),c) for c in against)
                    numerator=product(m)
                    scores.append((pct(numerator,denominator,n-k),numerator<denominator,
                                   numerator==denominator,closest,','.join(omit)))
                low=min(scores)
                high=max(scores)
                row=dict(group=group,mode=m,refs=r,omit=k,programs=n,individual=individual,
                         cases=len(scores),win_all=sum(x[1] for x in scores),tie_best=sum(x[2] for x in scores),
                         best_pct=low[0],best_against=low[3],best_omitted=low[4],
                         worst_pct=high[0],worst_against=high[3],worst_omitted=high[4])
                joint.append(row)
    return pairs,joint


def per_program(records):
    for group,data in records.items():
        for (program,mode),(score,sites,_) in data.items():
            if mode not in routes:
                continue
            row=dict(group=group,program=program,mode=mode)
            for base in controls+('placebo',):
                other,compare,_=data[program,base]
                for k in ('cycles','errors'):
                    row[k+'_'+base]=score[k]-other[k]
                # Independently check each error delta against the sum over PC.
                assert row['errors_'+base]==sum(site[2]-compare[pc][2] for pc,site in sites.items())
            yield row


def verify_existing(records,pairs):
    # Secondary check only, after all independent calculations.
    def indexed(file,keys):
        with file.open() as f:
            rows=list(csv.DictReader(f))
        out={tuple(r[k] for k in keys):r for r in rows}
        assert len(out)==len(rows)
        return out
    summary=indexed(route/'summary.csv',('group','mode','base'))
    results=indexed(route/'results.csv',('group','program','mode'))
    events=indexed(route/'events.csv',('group','program','mode'))
    assert len(events)==272
    for group,obs in records.items():
        for (program,mode),(measured,sites,extra) in obs.items():
            existing=results[group,program,mode]
            assert all(int(existing[k])==v for k,v in measured.items())
            if mode in routes:
                marked=events.pop((group,program,mode))
                assert all(int(marked[k])==v for k,v in extra.items())
    assert not events
    for row in pairs:
        original=summary[row['group'],row['mode'],row['base']]
        for k,v in row.items():
            if k in ('group','mode','base','cycles'):continue
            alias={'pct':'cycles','no_startup_pct':'exclude_startup','median_pct':'median',
                   'saved':'gross_saved','added':'gross_added'}.get(k,k)
            assert abs(float(original[alias])-v)<5.01e-8,(row,k,original[alias])
    print(len(pairs),'contrasts agree with route tables')


def render(rows):
    data=io.StringIO()
    w=csv.DictWriter(data,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:f'{v:.8f}' if isinstance(v,float) else v for k,v in row.items()})
    return data.getvalue().encode()


def overview(pairs,joint):
    results={(r['group'],r['mode'],r['base']):r['pct'] for r in pairs}
    omissions={(r['group'],r['mode'],r['omit']):r for r in joint if r['refs']==3}
    body=['| Cohort | Route | vs exit | vs older | vs repeat | vs placebo | Apps | Omit one | Omit two |',
          '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for g in datasets:
        for m in routes:
            line=[g,m]
            for c in controls+('placebo',):
                line.append(f'{results[g,m,c]:+.5f}' if c!=m else '—')
            base=omissions[g,m,0]
            line.append(f"{base['individual']}/{base['programs']}")
            for k in (1,2):
                x=omissions[g,m,k]
                line.append(f"{x['win_all']}/{x['cases']}")
            body.append('| '+' | '.join(line)+' |')
    return '\n'.join(body)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--scratch',type=Path,help='Preview only fully completed cohorts')
    mode.add_argument('--write',action='store_true',help='Regenerate the two local CSVs from the archives')
    args=parser.parse_args()
    placement()
    assert json.loads((route/'modes.json').read_text())=={k:['+loop_rule=1',f'+window={codes[k]}'] for k in routes}
    if args.scratch:
        anchors={a:(args.scratch/a).read_bytes() for _,_,_,a,_ in datasets.values()}
    else:
        anchors=archive(route/'anchors.tar.xz')
    assert len(anchors)==4
    allpairs=[]
    alljoint=[]
    records={}
    for group in datasets:
        sample=dataset(group,anchors,args.scratch)
        if sample is None:continue
        records[group]=sample[0]
        pairs,joint=comparisons(group,*sample)
        for m in routes:
            select=[r for r in joint if r['mode']==m and r['refs']==3]
            estimates=[round(r['pct'],6) for r in pairs if r['mode']==m]
            print(' ',m,estimates,'joint wins',[f"{x['win_all']}/{x['cases']}" for x in select])
        allpairs.extend(pairs)
        alljoint.extend(joint)
    assert not anchors
    if args.scratch:return
    assert len(allpairs)==60 and len(alljoint)==84
    programs=list(per_program(records))
    assert len(programs)==272
    verify_existing(records,allpairs)
    for name,data in [('paired.csv',allpairs),('joint.csv',alljoint),('programs.csv',programs)]:
        if args.write:(here/name).write_bytes(render(data))
        else:assert (here/name).read_bytes()==render(data)
    chart=overview(allpairs,alljoint)
    if args.write:
        print(chart)
    else:
        assert chart in (here/'README.md').read_text()
    print('4 anchors, 68 native references, 204 controls, 272 remapped runs, 84 joint tests')


if __name__=='__main__':
    main()
