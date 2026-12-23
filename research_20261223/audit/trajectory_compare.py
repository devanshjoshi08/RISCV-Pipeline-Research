"""Recompute repeated baseline totals and validate the two warmup conditions."""
from rank_compare import collect,validate
from pathlib import Path
import argparse,csv,hashlib,struct,sys

def stream_check(path,report):
    fields=['trace','input','sha256','records','roi_branches','roi_errors']
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(fields)
    for key,r in sorted(report.items()):
        p,t,pol,lag,_=key
        data=(path/f'{p}.{t}.policy{pol}.bin').read_bytes()
        n=miss=ordinal=time=0
        for pc,f,e,m,b in struct.iter_unpack('<QIIII',data):
            validate(ordinal<m<=2400000 and time<=f<e and b<4,key,m,f,e,b)
            ordinal=m;time=f
            if m<=400000:continue
            n+=1;miss+=int(b in (1,2))
        validate(n==r['branches']and miss==r['base_errors'],key,n,miss)
        out.writerow([t,r['input_sha256'],hashlib.sha256(data).hexdigest(),len(data)//24,n,miss])

def compare(base,full,repeat,roi):
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('trace base_err passive_saved passive_lost passive_local_gap passive_longest_direct full_err full_direct full_cycle_gain warm_fetch_change roi_err roi_direct roi_cycle_gain roi_local_gap roi_first_change'.split())
    validate(repeat.keys()==roi.keys(),'incomplete ROI pairs')
    for key,p in sorted(repeat.items()):
        b=base[key];f=full[key];r=roi[key]
        for k in b:validate(b[k]==p[k],'baseline repeat',key,k,b[k],p[k])
        for k in ['input_sha256','warm_fingerprint','roi_fetch','branches','profile','entries','lag','policy']:validate(p[k]==r[k],'warmup',key,k,p[k],r[k])
        validate(r['warm_changes']==0 and p['warm_changes']==0 and not p['roi_changes'],key)
        validate(r['roi_only']==1 and r['live']=='fresh' and p['live']=='off',key)
        validate(r['roi_changes']==r['fresh_saved']+r['fresh_lost'],key)
        validate(r['first_changed']>400000 if r['roi_changes'] else r['first_changed']==0,key)
        if not r['roi_changes']:validate(p['cycles']==r['cycles']and p['base_errors']==r['issued_errors'],key)
        out.writerow([p['trace'],b['base_errors'],b['fresh_saved'],b['fresh_lost'],p['direct_gap_saved']-p['direct_gap_lost'],p['longest_direct'],f['issued_errors'],f['fresh_saved']-f['fresh_lost'],b['roi_cycles']-f['roi_cycles'],f['roi_fetch']-b['roi_fetch'],r['issued_errors'],r['fresh_saved']-r['fresh_lost'],b['roi_cycles']-r['roi_cycles'],r['direct_gap_saved']-r['direct_gap_lost'],r['first_changed']])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--streams',type=Path)
    a=p.parse_args()
    raw=collect(['rank_repeat.csv'])
    if a.streams:stream_check(a.streams,raw)
    else:compare(collect(['rank_pilot.csv','rank_holdout.csv']),collect(['rank_active.csv']),raw,collect(['rank_roi.csv']))
