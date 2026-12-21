"""Verify the six-program window grid and recompute comparisons independently."""
import argparse
import csv
import hashlib
import io
import json
import math
import re
from statistics import median
from itertools import combinations
import tarfile
from pathlib import Path

from phases import APPS, ENTRY, HERE, REGIONS, records, reference
if not __debug__:
    raise RuntimeError('Run with assertions enabled')
WINDOW=HERE.parent/'window'
GROUPS={
    'long':{
        'exit':['+loop_rule=1','+window=0'],
        'both':['+loop_rule=2','+window=0'],
        'literalE':['+loop_rule=1','+window=0','+tc_local'],
        'repeat':['+loop_rule=1','+window=1'],
        'older':['+loop_rule=1','+window=2'],
        'combined':['+loop_rule=1','+window=1','+tc_local']},
    'native':{'native':[]},
    'ordinary':{'raw':[],'long':['+tc_p12'],'joint':['+tc_short']},
}
MODES=[m for group in GROUPS.values() for m in group]
PAIRS=[('repeat',b) for b in ('exit','older','raw','both','literalE','long','joint')]
PAIRS+=[('combined',b) for b in ('repeat','literalE','exit','older','raw')]
PAIRS+=[('older','exit'),('literalE','exit'),('both','exit')]
PAIRS+=[(m,'raw') for m in ('exit','older','both','literalE','long','joint','native')]
OBS='cycles first retired count cond errors targets redirects memory ordering branch'.split()
CHECK='retired cond errors done'.split()
NUMBERS=re.compile(r'SITE (\d+) (\d+) (\d+) (\d+) (\d+)')
VOTE=re.compile(r'OVERRIDE ([0-9a-f]{8}) ([01]) ([01]) ([01])')
REF=reference()
MANIFEST=records('manifest')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def phase_table():
    known={file:dg for dg,file in (s.split('  ') for s in (APPS/'evidence.sha256').read_text().splitlines())}
    for f in ['sites.csv','manifest.csv','elf.csv','audit.csv','unicorn.csv','attempts.csv']:
        assert digest((APPS/f).read_bytes())==known[f]
    result={p:{} for p in ENTRY}
    with (HERE/'phases.csv').open() as f:
        for row in csv.DictReader(f):
            p,pc=row['program'],int(row['pc'])
            n,t,_,_=REF[p][pc]
            cnt=[int(row[k]) for k in REGIONS]
            yes=[int(row[k+'_taken']) for k in REGIONS]
            assert sum(cnt)==n and sum(yes)==t and all(0<=y<=v for y,v in zip(yes,cnt))
            assert pc not in result[p]
            result[p][pc]=(row['symbol'],cnt,yes)
    for p,s in result.items():
        assert list(s)==list(REF[p])
        assert sum(v[1][2] for v in s.values())==int(records('audit')[p]['kernel_cond'])
        assert sum(v[1][2]+v[1][1] for v in s.values())==int(records('attempts')[p]['body_cond'])
    return result

def files(root,group,partial,builds):
    modes=GROUPS[group]
    spec=(WINDOW/(group+'.json')).read_bytes()
    assert json.loads(spec)==modes
    names={p+'_'+m+'.log':(p,m) for p in ENTRY for m in modes}
    if root:
        d=root/group
        if not d.is_dir() and partial:
            return
        assert d.is_dir()
        binary,config=json.loads((d/'run.json').read_text())
        assert config==digest(spec) and re.fullmatch('[0-9a-f]{64}',binary)
        if builds:
            arm='matched' if group=='long' else group
            assert binary==digest((builds/arm/'obj_dir/VTop').read_bytes())
        for path in sorted(d.glob('*.log')):
            key=names.pop(path.name)
            data=path.read_bytes()
            if partial and b'OBS cycles=' not in data:
                continue
            yield key,data
    else:
        with tarfile.open(WINDOW/(group+'.tar.xz'),'r|xz') as ar:
            for member in ar:
                assert member.isfile() and 0<member.size<150_000_000
                key=names.pop(member.name)
                data=ar.extractfile(member).read()
                assert len(data)==member.size
                yield key,data
    assert partial or not names,names

def header(m):
    if m=='native':
        return []
    trip=m in GROUPS['long']
    local=int(m in ('literalE','combined'))
    win=int(m in ('combined','repeat'))+2*int(m=='older')
    return ([f'TRIP {2 if m=="both" else 1}'] if trip else [])+[
        'TC_HISTORY W=64 K=56 P=12 enabled='+str(int(m in ('long','joint'))),
        'TC_LOCAL cap=63 enabled='+str(local),
        'TC_SHORT W=32 K=24 P=12 enabled='+str(local or int(m=='joint')),
    ]+([f'WINDOW {win}','QUANT 0'] if trip else [])

def numbers(s,kind,keys):
    pattern=kind+''.join(' '+k+r'=(\d+)' for k in keys)
    match=re.fullmatch(pattern,s)
    assert match,s
    return dict(zip(keys,map(int,match.groups())))

def parse(p,m,data):
    assert data.endswith(b'\n') and b'\r' not in data
    lines=data.decode('ascii').splitlines()
    pre=header(m)
    assert lines[:len(pre)]==pre,(p,m,lines[:len(pre)])
    i=len(pre)
    obs=numbers(lines[-1],'OBS',OBS)
    assert 0<obs['first']<=obs['cycles']<=30_000_000
    assert obs['retired']==obs['count']==int(MANIFEST[p]['instructions'])
    assert obs['cond']==int(MANIFEST[p]['conditional'])
    assert obs['memory']+obs['ordering']<=obs['redirects']<=obs['cycles']
    assert obs['branch']<=obs['redirects']
    if m in GROUPS['long']:
        helped=harmed=drops=0
        while not lines[i].startswith('TC_CHECK '):
            line=lines[i]
            i+=1
            if line=='AUDIT FIFO':
                drops+=1
                continue
            g=VOTE.fullmatch(line)
            assert g,(p,m,line)
            addr,old,new,actual=g.groups()
            assert 0<int(addr,16)<32768 and old!=new
            helped+=int(new==actual)
            harmed+=int(old==actual)
        assert helped+harmed+drops<=obs['cond']
    else:
        helped=harmed=drops=''
    check=numbers(lines[i],'TC_CHECK',CHECK)
    assert check['done']==1 and all(obs[k]==check[k] for k in CHECK[:-1])
    sites={}
    for line in lines[i+1:-1]:
        g=NUMBERS.fullmatch(line)
        assert g,line
        pc,n,t,e,q=map(int,g.groups())
        assert pc not in sites and (n,t)==REF[p][pc][:2]
        assert 0<=q<=t and 0<=e<=n-q
        sites[pc]=(e,q)
    assert list(sites)==list(REF[p])
    assert (obs['errors'],obs['targets'])==tuple(map(sum,zip(*sites.values())))
    normalized=('\n'.join(lines[i:])+'\n').encode()
    stats=dict(program=p,mode=m,**obs,override_correct=helped,override_wrong=harmed,fifo=drops,
               later_clears=(obs['cycles']-1)//(1<<20),log_sha256=digest(data))
    return stats,sites,normalized

def verify(root=None,partial=False,builds=None):
    rows={}
    for group in GROUPS:
        for (p,m),data in files(root,group,partial,builds):
            assert (p,m) not in rows
            rows[p,m]=parse(p,m,data)
    for p in ENTRY:
        if not partial or ((p,'raw') in rows and (p,'native') in rows):
            assert rows[p,'raw'][2]==rows[p,'native'][2],p
    return rows

def bounds(n,t,e,q,k,v):
    # q taken-target mistakes occupy taken slots and cannot be direction misses.
    # At least max(0, q-v) of them must lie outside the selected k observations.
    lo=max(0,e-((n-k)-max(0,q-v)))
    hi=min(e,k-max(0,q-(t-v)))
    assert 0<=lo<=hi<=e
    return lo,hi

def detailed(p,m,base,rows,phases):
    a,x,_=rows[p,m]
    b,y,_=rows[p,base]
    delta={k:a[k]-b[k] for k in ('cycles','errors','targets','redirects','memory','ordering','branch','later_clears')}
    ds={pc:x[pc][0]-y[pc][0] for pc in x}
    assert sum(ds.values())==delta['errors']
    reg={'startup':0,'driver':0,'calls':0,'check':0,'mixed':0}
    call_lo=call_hi=body_lo=body_hi=constant=0
    for pc,diff in ds.items():
        n,t,_,_=REF[p][pc]
        _,num,yes=phases[p][pc]
        used=[r for r,nr in zip(REGIONS,num) if nr]
        reg[used[0] if len(used)==1 else 'mixed']+=diff
        if t in (0,n):
            constant+=diff
        for subset in ((2,),(1,2)):
            k=sum(num[j] for j in subset)
            v=sum(yes[j] for j in subset)
            (lo,hi),(cl,ch)=[bounds(n,t,*arm[pc],k,v) for arm in (x,y)]
            if len(subset)==1:
                call_lo+=lo-ch
                call_hi+=hi-cl
            else:
                body_lo+=lo-ch
                body_hi+=hi-cl
    assert sum(reg.values())==delta['errors']
    ratio=a['cycles']/b['cycles']
    post=(a['cycles']-a['first']+1)/(b['cycles']-b['first']+1)
    metrics=dict(**delta,**{'only_'+k:v for k,v in reg.items()},
                 calls_lo=call_lo,calls_hi=call_hi,body_lo=body_lo,body_hi=body_hi,
                 constant=constant,fewer_sites=sum(d<0 for d in ds.values()),
                 more_sites=sum(d>0 for d in ds.values()),gross_saved=-sum(min(d,0) for d in ds.values()),
                 gross_added=sum(max(d,0) for d in ds.values()))
    return ratio,post,metrics,ds

def csv_data(rows):
    text=io.StringIO()
    w=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:f'{v:.7f}' if isinstance(v,float) else v for k,v in r.items()})
    return text.getvalue().encode()

def gmean(xs):
    assert xs
    return math.prod(xs)**(1/len(xs))

def pct(ratio):
    return 100*(ratio-1)

def report(rows,phases):
    assert len(rows)==len(ENTRY)*len(MODES)==60
    by_app=[]
    summary=[]
    extremes=[]
    for mode,base in PAIRS:
        ds={p:detailed(p,mode,base,rows,phases) for p in ENTRY}
        ratios=[v[0] for v in ds.values()]
        post=[v[1] for v in ds.values()]
        changes=[v[2] for v in ds.values()]
        total={k:sum(c[k] for c in changes) for k in changes[0]}
        mean=gmean(ratios)
        omit=[pct(gmean(ratios[:i]+ratios[i+1:])) for i in range(len(ratios))]
        # Descriptive extension after seeing the six primary results.
        omit_two=[(pct(gmean([v[0] for p,v in ds.items() if p not in omit_names])),omit_names)
                  for omit_names in combinations(ENTRY,2)]
        for p,(ratio,after,metrics,pcd),loo in zip(ENTRY,ds.values(),omit):
            by_app.append(dict(mode=mode,base=base,program=p,cycle_pct=pct(ratio),
                    post_first_pct=pct(after),without_program_pct=loo,**metrics))
            for label,asc in (('saved',True),('added',False)):
                pcs=[pc for pc,d in pcd.items() if (d<0 if asc else d>0)]
                if not pcs:
                    continue
                pc=min(pcs,key=lambda a:(-abs(pcd[a]),a))
                sym,num,_=phases[p][pc]
                region='+'.join(r for r,n in zip(REGIONS,num) if n)
                extremes.append(dict(mode=mode,base=base,program=p,extreme=label,pc=pc,symbol=sym,
                    region=region,count=REF[p][pc][0],mode_errors=rows[p,mode][1][pc][0],
                    base_errors=rows[p,base][1][pc][0],delta=pcd[pc]))
        summary.append(dict(mode=mode,base=base,geo_pct=pct(mean),wins=sum(r<1 for r in ratios),
            ties=ratios.count(1),losses=sum(r>1 for r in ratios),median_pct=median(map(pct,ratios)),
            omit_min_pct=min(omit),omit_max_pct=max(omit),post_first_pct=pct(gmean(post)),
            clock_period_break_even_pct=pct(1/mean),**total,
            omit_two_min_pct=min(omit_two)[0],omit_two_max_pct=max(omit_two)[0],
            omit_two_max_programs='+'.join(max(omit_two)[1]),
            omit_two_faster=sum(change<0 for change,_ in omit_two)))
    return {'runs':[rows[p,m][0] for p in ENTRY for m in MODES],
            'summary':summary,'paired':by_app,'extremes':extremes}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scratch',type=Path,help='Directory containing long/, native/ and ordinary/ logs')
    ap.add_argument('--builds',type=Path,help='Check run.json binaries against three scratch builds')
    ap.add_argument('--partial',action='store_true',help='Check only complete scratch logs. No archive or score writes.')
    ap.add_argument('--write',action='store_true',help='Generate summary tables from a complete grid')
    a=ap.parse_args()
    if (a.builds or a.partial) and not a.scratch or a.partial and a.write:
        ap.error('partial and build checks require scratch, and partial results cannot be written')
    phases=phase_table()
    rows=verify(a.scratch,a.partial,a.builds)
    print('Verified',len(rows),'jobs,',sum(len(v[1]) for v in rows.values()),'site records')
    if a.partial:
        return
    tables=report(rows,phases)
    for name,data in tables.items():
        encoded=csv_data(data)
        path=HERE/(name+'.csv')
        if a.write:
            path.write_bytes(encoded)
        else:
            assert path.read_bytes()==encoded,path
    print('Native and raw match for all six. Program cycle changes, percent')
    for t in tables['summary']:
        print(t['mode'],t['base'],f"{t['geo_pct']:+.5f}",t['wins'],t['ties'],t['losses'])
if __name__=='__main__':
    main()
