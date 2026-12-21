"""Check the distinct supplementary cohort, preserving every guarded override record."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
from math import prod
from pathlib import Path
import re
import statistics
import sys
import tarfile

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent
FROZEN=('fannkuch','sieve','sqlend','fix16','tlsf','fastlz','optparse','rectpack')
PACKS={'native':('native',),'sim':('raw','long','projection','joint'),
       'guard':('base','baseJ','exit','exitJ','both','bothJ'),
       'q':('literal','quantized'),'qloop':('literalL','quantizedL')}
MODES=sum(PACKS.values(),())
FIELDS='cycles first retired count cond errors targets redirects memory ordering branch'.split()
PRIMARY=('literalL','both')
# Include every non-native arm as a direct comparator for the primary candidate.
PAIRS=[PRIMARY]+[('literalL',b) for b in MODES if b not in (*PRIMARY,'native')]
PAIRS+= [(m,b) for m in ('quantizedL','bothJ','exitJ') for b in ('both','exit','raw','bothJ') if m!=b]
PAIRS+= [(m,b) for m in ('literal','quantized') for b in ('raw','projection','joint','both')]
PAIRS+= [('joint','raw'),('long','raw'),('projection','raw'),('joint','projection'),
         ('base','raw'),('baseJ','joint'),('baseJ','base'),('exit','raw'),('both','raw'),
         ('exit','base'),('both','base'),('both','exit'),('joint','both'),('joint','exit'),
         ('exitJ','joint'),('bothJ','joint'),('bothJ','exitJ'),('quantized','literal')]
assert len(set(PAIRS))==len(PAIRS) and len(MODES)==len(set(MODES))==15


def read(path):
    with path.open(newline='') as src:
        return list(csv.DictReader(src))


def references(folder):
    manifest=read(folder/'manifest.csv')
    meta={r['program']:r for r in manifest}
    assert 3<=len(meta)==len(manifest)<=len(FROZEN) and set(meta)<=set(FROZEN)
    for earlier in ('inputs','newapps'):
        prev=read(HERE.parent/earlier/'manifest.csv')
        assert set(meta).isdisjoint(r['program'] for r in prev)
        for field in ('rom_sha256','trace_sha256'):
            assert {m[field] for m in manifest}.isdisjoint(r[field] for r in prev)
    attempts=read(folder/'attempts.csv')
    assert {r['program'] for r in attempts}==set(FROZEN)
    accepted=[r for r in attempts if r['status']=='pass']
    assert len(accepted)==len(meta) and {r['program'] for r in accepted}==set(meta)
    for r in accepted:
        assert r['instructions']==meta[r['program']]['instructions']
        assert 1<=int(r['repetitions'])<=128
        assert r['clean_a0']=='600d0001' and r['clean_a0']!=r['fault_a0']
    unicorn={r['program']:r for r in read(folder/'unicorn.csv')}
    assert unicorn.keys()==meta.keys()
    refs={p:{} for p in meta}
    for r in read(folder/'sites.csv'):
        p=r['program']
        pc=int(r['pc'])
        n=int(r['count'])
        taken=int(r['taken'])
        w=int(r['word'],16)
        assert w&127==99 and (w>>12)&7 not in (2,3)
        imm=((w>>8&15)*2+(w>>25&63)*32+(w>>7&1)*2048-(w>>31)*4096)
        assert pc+imm==int(r['target']) and imm!=4
        assert pc not in refs[p] and 4096<=pc<65536 and pc%4==0 and 0<=taken<=n and n>0
        refs[p][pc]=(n,taken,pc+imm,w)
    for p,r in meta.items():
        assert 500_000<=int(r['instructions'])<=2_000_000
        assert r['instructions']==unicorn[p]['instructions']
        assert int(r['traps'])==int(r['never_written_bytes_read'])==0
        assert int(r['conditional'])==int(unicorn[p]['conditional'])==sum(a[0] for a in refs[p].values())
        assert int(unicorn[p]['taken'])==sum(a[1] for a in refs[p].values())
    return meta,refs


def jobs(scratch,programs):
    for archive,modes in PACKS.items():
        wanted={f'{p}_{m}.log':(p,m) for p in programs for m in modes}
        if scratch:
            folder=scratch/archive
            assert {f.name for f in folder.glob('*.log')}==set(wanted)
            for f in sorted(folder.glob('*.log')):
                yield wanted.pop(f.name),f.read_bytes()
        else:
            path=HERE.parent/'blind'/(archive+'.tar.xz')
            with tarfile.open(path,'r|xz') as src:
                for member in src:
                    assert member.isfile() and 0<member.size<1<<27
                    yield wanted.pop(member.name),src.extractfile(member).read()
        assert not wanted


def headers(mode):
    if mode=='native':
        return []
    q=mode in PACKS['q']+PACKS['qloop']
    if mode in PACKS['guard']:
        rule=PACKS['guard'].index(mode)//2
    else:
        rule=2 if mode in PACKS['qloop'] else None
    lines=[] if rule is None else [f'TRIP {rule}']
    long=mode in ('joint','long') or mode.endswith('J')
    local=q or mode=='projection'
    short=local or mode=='joint' or mode.endswith('J')
    lines.extend([f'TC_HISTORY W=64 K=56 P=12 enabled={int(long)}',
                  f'TC_LOCAL cap=63 enabled={int(local)}',f'TC_SHORT W=32 K=24 P=12 enabled={int(short)}'])
    if q:
        lines.append(f'QUANT {int(mode.startswith("quantized"))}')
    return lines


def parse(p,m,buf,meta,refs):
    assert buf.endswith(b'\n') and buf.count(b'TC_CHECK ')==buf.count(b'OBS cycles=')==1
    for header in headers(m):
        x,buf=buf.split(b'\n',1)
        assert x.decode('ascii')==header,(p,m,x,header)
    pre,body=buf.split(b'TC_CHECK ')
    events=[]
    drops=0
    for line in pre.splitlines():
        assert m in PACKS['guard']+PACKS['qloop']
        if line==b'AUDIT FIFO':
            drops+=1
            continue
        msg=re.fullmatch(rb'OVERRIDE ([a-f0-9]{8}) ([01]) ([01]) ([01])',line)
        assert msg and m not in ('base','baseJ'),(p,m,line)
        addr,old,new,actual=msg.groups()
        assert old!=new and 0<int(addr,16)<32768
        events.append((int(addr,16),int(old),int(new),int(actual)))
    check,*sites,last=body.decode('ascii').splitlines()
    label,*tokens=last.split()
    assert label=='OBS' and len(tokens)==len(FIELDS)
    obs={}
    for k,t in zip(FIELDS,tokens):
        assert re.fullmatch(k+'=[0-9]+',t)
        obs[k]=int(t.split('=')[1])
    assert check=='retired={retired} cond={cond} errors={errors} done=1'.format(**obs)
    assert obs['retired']==obs['count']==int(meta['instructions']) and obs['cond']==int(meta['conditional'])
    assert 0<obs['first']<=obs['cycles']<=10_000_000
    assert max(obs['branch'],obs['ordering'],obs['memory'])<=obs['redirects']
    result={}
    for line in sites:
        match=re.fullmatch(r'SITE (\d+) (\d+) (\d+) (\d+) (\d+)',line)
        assert match,(p,m,line)
        pc,n,t,e,target=map(int,match.groups())
        assert pc not in result and (n,t)==refs[pc][:2],(p,m,line)
        assert target<=t and e+target<=n
        result[pc]=e,target
    assert result.keys()==refs.keys()
    assert sum(v[0] for v in result.values())==obs['errors']
    assert sum(v[1] for v in result.values())==obs['targets']
    flips=Counter((actual,new) for _,_,new,actual in events)
    obs.update(overrides=len(events),corrected=flips[0,0]+flips[1,1],
               introduced=flips[0,1]+flips[1,0],into_taken=flips[0,1]+flips[1,1],
               addresses=len({v[0] for v in events}),fifo_drops=drops,
               prefix_sha256=sha256(pre).hexdigest())
    assert obs['corrected']+obs['introduced']==obs['overrides']
    return obs,result,pre.replace(b'AUDIT FIFO\n',b''),body


def gm(changes):
    return prod(changes)**(1/len(changes))


def comparison(data,programs,m,b):
    per=[]
    delta={}
    ratios=[]
    after=[]
    for p in programs:
        x,s,over_x,_=data[p,m]
        y,t,over_y,_=data[p,b]
        ratios.append(x['cycles']/y['cycles'])
        after.append((x['cycles']-x['first']+1)/(y['cycles']-y['first']+1))
        d={pc:s[pc][0]-t[pc][0] for pc in s}
        assert sum(d.values())==x['errors']-y['errors']
        delta.update({(p,pc):v for pc,v in d.items()})
        pc=min(d,key=lambda z:(-abs(d[z]),z))
        per.append(dict(program=p,candidate=m,base=b,change_pct=100*(ratios[-1]-1),
                        **{'delta_'+k:x[k]-y[k] for k in ('cycles','errors','targets','redirects','branch',
                                                           'memory','ordering','corrected','introduced','fifo_drops')},
                        lower_sites=sum(v<0 for v in d.values()),higher_sites=sum(v>0 for v in d.values()),
                        largest_pc=pc if d[pc] else '',largest_change=d[pc],
                        without_largest=sum(d.values())-d[pc],same_site_counts=int(s==t),
                        same_override_log=int(over_x==over_y),candidate_flips=x['overrides'],base_flips=y['overrides']))
    def omitted(n):
        return [100*(gm([v for j,v in enumerate(ratios) if j not in drop])-1)
                for drop in combinations(range(len(programs)),n)]
    omit1=omitted(1)
    omit2=omitted(2)
    for row,loo in zip(per,omit1):
        row['omit_change_pct']=loo
        row['omit_errors']=sum(delta.values())-row['delta_errors']
    peak=min(delta,key=lambda k:(-abs(delta[k]),k))
    avg=gm(ratios)
    summary=dict(candidate=m,base=b,programs=len(programs),change_pct=100*(avg-1),
                 no_startup_pct=100*(gm(after)-1),max_period_change_pct=100*(1/avg-1),
                 lower=sum(v<1 for v in ratios),equal=ratios.count(1),higher=sum(v>1 for v in ratios),
                 median_pct=100*(statistics.median(ratios)-1),
                 min1=min(omit1),max1=max(omit1),min2=min(omit2),max2=max(omit2),
                 **{k:sum(r[k] for r in per) for k in per[0] if k.startswith('delta_')},
                 same_overrides=sum(r['same_override_log'] for r in per),
                 same_sites=sum(r['same_site_counts'] for r in per),
                 lower_sites=sum(v<0 for v in delta.values()),higher_sites=sum(v>0 for v in delta.values()),
                 gross_saved=-sum(min(0,v) for v in delta.values()),gross_added=sum(max(0,v) for v in delta.values()),
                 largest_program=peak[0] if delta[peak] else '',largest_pc=peak[1] if delta[peak] else '',
                 largest_change=delta[peak],without_largest=sum(delta.values())-delta[peak])
    return summary,per


def analyze(meta,refs,records,table):
    data={}
    for (p,m),buffer in records:
        assert (p,m) not in data
        data[p,m]=parse(p,m,buffer,meta[p],refs[p])
    assert set(data)=={(p,m) for p in meta for m in MODES}
    for p in meta:
        assert data[p,'raw']==data[p,'native'],p
    print('Verified',len(data),'jobs with',sum(len(v) for v in refs.values()),'program-PC pairs',file=sys.stderr)
    if table=='arms':
        for p in meta:
            for m in MODES:
                yield dict(program=p,mode=m,**data[p,m][0])
    elif table=='sites':
        for p in meta:
            for pc,(n,t,target,w) in sorted(refs[p].items()):
                scores={m:data[p,m][1][pc][0] for m in MODES if m!='native'}
                yield dict(program=p,pc=pc,word=f'{w:08x}',target=target,count=n,taken=t,
                           **scores,primary_change=scores['literalL']-scores['both'])
    elif table in ('pairs','influence'):
        for m,b in PAIRS:
            if table=='influence' and (m,b)!=PRIMARY:
                continue
            summary,per=comparison(data,list(meta),m,b)
            yield from ([summary] if table=='pairs' else per)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('table',choices=('arms','pairs','influence','sites'))
    ap.add_argument('--scratch',type=Path,help='Directory of complete native, sim, guard, q and qloop logs')
    ap.add_argument('--references',type=Path,default=HERE.parent/'finalapps')
    args=ap.parse_args()
    meta,refs=references(args.references)
    rows=list(analyze(meta,refs,jobs(args.scratch,meta),args.table))
    writer=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:f'{v:.7f}' if type(v) is float else v for k,v in row.items()})
