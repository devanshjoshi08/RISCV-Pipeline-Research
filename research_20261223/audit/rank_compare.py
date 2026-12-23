"""Audit the active and passive rank comparisons. Prefix members remain clustered."""
import argparse,csv,sys
from collections import Counter
from pathlib import Path
def validate(condition,*ctx):
    if not condition:raise ValueError(ctx)
def collect(files,entries=256,all_pc=False):
    out={}
    for f in files:
        with open(f) as data:
            for r in csv.DictReader(data):
                if r['stage']!='exec' or int(r['entries'])!=entries:continue
                if r['pc']!='0x0' and not all_pc:continue
                for k,v in r.items():
                    if v.isdigit():r[k]=int(v)
                key=r['profile'],r['trace'],r['policy'],r['lag'],r['pc']
                validate(key not in out,f,key)
                validate(not r['missing_operands'] and not r['mismatch_operands'],f,key)
                validate(r['roi_cycles']==r['cycles']-r['roi_fetch'],f,key)
                rule=r['live'];difference=r['base_errors']-r['issued_errors']
                validate(difference==(r[rule+'_saved']-r[rule+'_lost'] if rule!='off' else 0),f,key)
                out[key]=r
    return out
def anchors():
    data=collect(['rank_pilot.csv'],0,True)
    matches=0
    for r in csv.DictReader(open('anchor_residual.csv')):
        if r['profile']!='pip':continue
        key=r['profile'],r['trace'],2,2,r['pc']
        if key not in data:continue
        z=data[key]
        # End-of-file branch executions may be absent. Compare complete events.
        if z['branches']!=int(r['events']):continue
        validate(z['base_errors']==int(r['err']),key)
        for a,b in [('rat','rat'),('rfile','ret'),('armed','arb')]:
            for stat in ['n','saved','lost']:
                akey=a+'_'+stat;bkey=b+'_'+stat
                validate(z[akey]==int(r[bkey]),key,akey,z[akey],int(r[bkey]))
        matches+=1
    validate(matches>=7,'missing cross-implementation matches',matches)
    return matches
def run(a):
    passive=collect(a.passive,a.entries)
    active=collect(a.active,a.entries)if a.active else {}
    if active:validate(passive.keys()==active.keys(),'missing pair',set(passive)^set(active))
    counts={}
    for key,p in passive.items():
        profile,trace,pol,lag,_=key
        validate(p['live']=='off',key)
        name,member,chunk=trace.split('_')
        discovery=name in {'compress','int'} and member=='0'
        groups=['all','discovery' if discovery else 'other','member'+member]
        if chunk=='0':groups+=['first']
        if member=='2' or member=='1' and name in {'fp','infra'}:groups+=['extension']
        y=Counter(windows=1,branches=p['branches'],base=p['base_errors'],start=p['roi_fetch'],cycles=p['roi_cycles'])
        for mode in ['fresh','rat','armed','rfile','frozen','select']:
            for k in ['n','saved','lost']:y[mode+'_'+k]=p[mode+'_'+k]
        if active:
            b=active[key]
            for k in ['profile','policy','lag','stock','source','entries','input_sha256','branches','target','view']:validate(p[k]==b[k],key,k)
            rule=b['live'];validate(rule!='off',key)
            y.update({'issued':b['issued_errors'],'corrected':p['base_errors']-b['issued_errors'],'direct_saved':b[rule+'_saved'],'direct_lost':b[rule+'_lost'],'elsewhere':p['base_errors']-b['base_errors'],'cycles_active':b['roi_cycles'],'cycles_difference':p['roi_cycles']-b['roi_cycles']})
            validate(y['corrected']==y['direct_saved']-y['direct_lost']+y['elsewhere'],key)
        counts[trace]=y
        for g in groups:counts.setdefault('@'+g,Counter()).update(y)
    writer=csv.writer(sys.stdout,lineterminator='\n')
    keys=list(next(iter(counts.values())).keys())
    writer.writerow(['sample']+keys)
    for k,c in sorted(counts.items()):writer.writerow([k]+[c[v]for v in keys])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--passive',nargs='+',default=['rank_pilot.csv','rank_holdout.csv'])
    p.add_argument('--entries',type=int,default=256)
    p.add_argument('--active',nargs='+')
    p.add_argument('--anchors',action='store_true')
    args=p.parse_args()
    if args.anchors:print('Cross-implementation exact PCs',anchors(),file=sys.stderr)
    run(args)
