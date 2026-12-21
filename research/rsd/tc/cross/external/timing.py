"""Verify passive phase measurements against unchanged hardware logs and the locked traces."""
import argparse
import io
from pathlib import Path
from statistics import median
import tarfile

from phases import ENTRY, HERE, REGIONS, records
from replay import split_log
from verify import (MODES, PAIRS, REF, csv_data, digest, gmean, pct, phase_table,
                    report, verify)

FIELDS='first last charged instructions cond taken errors targets'.split()
DISTINCT=('cond','taken','errors','targets')
ROIS=(*REGIONS,'body')
DEST=HERE/'retirement.tar.xz'

def parse(raw,row,p,ref):
    old,new=split_log(raw)
    obs,sites,_=row
    assert digest(old)==obs['log_sha256']
    assert new.endswith(b'\n') and b'\r' not in new
    regions=[]
    groups=[]
    for line in new.decode('ascii').splitlines():
        tag,*values=line.split(' ')
        i,*xs=map(int,values)
        if tag=='RPH':
            assert len(xs)==len(FIELDS) and i==len(regions)
            groups.append({})
            regions.append(dict(zip(FIELDS,xs)))
        else:
            assert tag=='SPH' and i==len(regions)-1
            pc,n,t,e,q=xs
            assert pc not in groups[i] and n>0 and 0<=q<=t<=n and 0<=e<=n-q
            assert (n,t)==(ref[pc][1][i],ref[pc][2][i])
            groups[i][pc]=(n,t,e,q)
    assert len(regions)==4
    for i,(r,g) in enumerate(zip(regions,groups)):
        assert g and list(g)==[pc for pc in ref if ref[pc][1][i]]
        assert tuple(r[k] for k in DISTINCT)==tuple(map(sum,zip(*g.values())))
        assert 0<r['first']<=r['last']<=obs['cycles']
        assert 0<r['cond']<=r['instructions'] and r['charged']>=0
    for pc,(e,q) in sites.items():
        total=tuple(map(sum,zip(*(g[pc] for g in groups if pc in g))))
        assert total==(*REF[p][pc][:2],e,q)
    for f in ('charged','instructions','cond','errors','targets'):
        assert sum(r[f] for r in regions)==obs[{'charged':'cycles','instructions':'retired'}.get(f,f)]
    boot,driver,calls,check=regions
    assert boot['first']==obs['first'] and check['last']==obs['cycles']
    assert boot['charged']==boot['last']
    b=records('attempts')[p]
    a=records('audit')[p]
    assert calls['instructions']==int(a['kernel']) and calls['cond']==int(a['kernel_cond'])
    body={k:driver[k]+calls[k] for k in FIELDS[2:]}
    body['first']=min(driver['first'],calls['first'])
    body['last']=max(driver['last'],calls['last'])
    assert boot['last']<=body['first']<=body['last']<=check['first']
    assert body['charged']==body['last']-boot['last']
    assert check['charged']==check['last']-body['last']
    assert body['instructions']==int(b['body']) and body['cond']==int(b['body_cond'])
    return dict(zip(ROIS,regions+[body])),new

def load(logs,original,ref):
    names={p+'_'+m+'.log':(p,m) for p in ENTRY for m in MODES}
    if logs:
        assert {p.name for p in logs.glob('*.log')}==set(names)
        data={v:(logs/k).read_bytes() for k,v in names.items()}
    else:
        data={}
        with tarfile.open(DEST,'r|xz') as ar:
            for entry in ar:
                assert entry.isfile() and 0<entry.size<150_000_000
                data[names.pop(entry.name)]=ar.extractfile(entry).read()
            assert not names
    exact={}
    for p in ENTRY:
        for m in MODES:
            exact[p,m],post=parse(data[p,m],original[p,m],p,ref[p])
            if m=='raw':
                assert post==split_log(data[p,'native'])[1],p
    return data,exact

def archive(data):
    with tarfile.open(DEST,'x:xz',preset=3) as ar:
        for p,m in sorted(data):
            hdr=tarfile.TarInfo(p+'_'+m+'.log')
            hdr.size=len(data[p,m])
            ar.addfile(hdr,io.BytesIO(data[p,m]))

def span(r):
    return r['last']-r['first']+1

def compare(exact,original):
    totals=[]
    for m,b in PAIRS:
        metrics=[]
        for p in ENTRY:
            test=exact[p,m]
            base=exact[p,b]
            ratio=span(test['body'])/span(base['body'])
            counts={reg+'_'+k:test[reg][k]-base[reg][k] for reg in ROIS for k in ('charged','errors','targets')}
            obs=[original[p,arm][0] for arm in (m,b)]
            for col in ('charged','errors','targets'):
                key='cycles' if col=='charged' else col
                assert sum(counts[reg+'_'+col] for reg in REGIONS)==obs[0][key]-obs[1][key]
            assert counts['calls_errors']+counts['driver_errors']==counts['body_errors']
            metrics.append((ratio,test['body']['charged']/base['body']['charged'],counts))
        rs=[v[0] for v in metrics]
        omit=[pct(gmean(rs[:i]+rs[i+1:])) for i in range(len(rs))]
        deltas={k:sum(v[2][k] for v in metrics) for k in metrics[0][2]}
        totals.append(dict(mode=m,base=b,body_span_geo_pct=pct(gmean(rs)),wins=sum(r<1 for r in rs),
            ties=rs.count(1),losses=sum(r>1 for r in rs),body_median_pct=median(map(pct,rs)),
            omit_min_pct=min(omit),omit_max_pct=max(omit),
            body_charged_geo_pct=pct(gmean([v[1] for v in metrics])),**deltas))
    return totals

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--logs',type=Path,help='Check relinked logs in scratch rather than the archive')
    ap.add_argument('--original',type=Path,help='Original scratch results if archives are unavailable')
    ap.add_argument('--record',action='store_true',help='Generate tables and save the passive logs')
    a=ap.parse_args()
    if a.record and not a.logs:
        ap.error('provide --logs to collect an archive')
    rows=verify(a.original)
    phases=phase_table()
    original=report(rows,phases)
    data,exact=load(a.logs,rows,phases)
    per_run=[]
    for p in ENTRY:
        for m in MODES:
            for reg in ROIS:
                r=exact[p,m][reg]
                # Calls and driver are interleaved. Their first-to-last span is not an isolated runtime.
                per_run.append(dict(program=p,mode=m,region=reg,first=r['first'],last=r['last'],
                               span=span(r) if reg not in ('driver','calls') else '',
                               **{k:r[k] for k in FIELDS[2:]}))
    for pair in original['paired']:
        p,m,b=(pair[k] for k in ('program','mode','base'))
        for reg in ('calls','body'):
            err=exact[p,m][reg]['errors']-exact[p,b][reg]['errors']
            assert pair[reg+'_lo']<=err<=pair[reg+'_hi']
    comparison=compare(exact,rows)
    for k,table in [('timing',per_run),('regions',comparison)]:
        dst=HERE/(k+'.csv')
        if a.record:
            dst.write_bytes(csv_data(table))
        else:
            assert dst.read_bytes()==csv_data(table)
    if a.record:
        archive(data)
    print('Verified all 60 replays against the original logs, region profiles and native/raw pairs')
    for r in comparison:
        print(r['mode'],r['base'],f"{r['body_span_geo_pct']:+.5f}",r['wins'],r['ties'],r['losses'],
              'errors',*[r[k+'_errors'] for k in REGIONS])
if __name__=='__main__':
    main()
