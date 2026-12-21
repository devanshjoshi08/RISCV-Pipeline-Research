"""Separate intervention from matched full-suite memory-policy sensitivity."""
import csv,sys,statistics as st,tarfile,re
from pathlib import Path
here=Path(__file__).resolve().parent
assert __debug__
def read(k):
    with (here/(k+'.csv')).open() as f:return list(csv.DictReader(f))
def load(batch):
    return {(r['program'],r['model'],r['mode']):r for r in batch if r['model'] in ('ct','cl','lp') and r['mode'] in ('30','38')}
def raw():
    data={}
    for label in ['dev','eight','new','extra_dev','extra_eight','extra_new']:
        data.update(load(read('../../run/'+label)))
    data.update(load(r for r in read('../transfer') if r['policy']=='ordinary'))
    assert len(data)==270
    for key,r in load(read('../../transfer/rtl/rtltransfer')).items():
        assert all(data[key][f]==v for f,v in r.items())
    return data
def pair(r,c):
    assert r['mode']=='30' and c['mode']=='38'
    assert all(r[k]==c[k] for k in ['program','model','sha256','instructions','conditional','sweep'])
    return int(c['cycles'])/int(r['cycles'])
def pct(r):return f'{100*(r-1):+.6f}'
def native_times():
    # No launch defaults inferred for this field. Inspect the unmodified log.
    out={}
    with tarfile.open(here.parent/'train_0_transfer.tar.xz','r|xz') as t:
        for e in t:
            if e.name.startswith('gsm_dec_') and e.name.endswith('/sim.log'):
                log=t.extractfile(e).read()
                entries=re.findall(rb'^APPLIED (\d+) (\d+) (\d+) 0$',log,re.M)
                assert 0<len(entries)<40
                live=[int(c) for cy,c,idx in entries if int(idx)==14]
                assert len(live)<=1
                out[e.name.split('/')[0].split('_')[-1]]=str(live[0]) if live else ''
    assert len(out)==6
    return out
def intervention():
    native=native_times()
    header='model policy raw_cycles p12_cycles cycle_difference cycle_pct raw_errors p12_errors raw_memory p12_memory raw14_committed p12_14_committed'.split()
    writer.writerow(header)
    ordinary=raw()
    for table in ('ct','cl','lp'):
        rows=read('gsm' if table=='ct' else 'loopgsm')
        for policy in ('native','suppress','inject','placebo','sweep'):
            r,c=[ordinary['gsm_dec',table,m] for m in ('30','38')]
            def time(a):return a.get('first14_commits','')
            if policy!='native':
                a,b=[q for q in rows if q['model']==table and q['treatment']==policy]
                if policy=='placebo':
                    for x,y in [(r,a),(c,b)]:
                        assert all(x[k]==y[k] for k in 'cycles instructions sha256 direction_miss branch_recoveries memory_recoveries reads writes'.split())
                if policy=='inject':assert time(a)==time(b)=='536517'
                if policy=='suppress':assert not time(a) and not time(b)
                r,c=a,b
            else:
                # Verify the placebo agrees at the actual write position as well.
                a,b=[q for q in rows if q['model']==table and q['treatment']=='placebo']
                assert (time(a),time(b))==(native[table+'30'],native[table+'38'])
            writer.writerow([table,policy,r['cycles'],c['cycles'],int(c['cycles'])-int(r['cycles']),pct(pair(r,c)),
                r['direction_miss'],c['direction_miss'],r['memory_recoveries'],c['memory_recoveries'],time(a),time(b)])
def sensitivity():
    ordinary=raw()
    rotated=load(read('rotate'))
    for f in ('Dev','New'):
        old=load(read('../../../e29/clear'+f))
        for key,r in old.items():
            if key[2]=='30' and key[1] in ('ct','cl'):
                assert key not in rotated
                rotated[key]=r
    assert len(rotated)==180
    for key,r in rotated.items():
        assert r['sweep']=='1' and r['sha256']==ordinary[key]['sha256']
    for r in read('gsm')+read('loopgsm'):
        if r['treatment']=='sweep' and r['model']!='lp':
            assert r==rotated[r['program'],r['model'],r['mode']]
    names={p for p,m,h in rotated}
    new={r['program'] for r in read('../../unseen/branches')}
    final={r['program'] for r in read('../../transfer/branches')}
    assert len(names)==45 and len(new)==11 and len(final)==8 and not (new & final)
    writer.writerow('cohort model memory programs cycle_pct wins ties losses omit_min_pct omit_max_pct cycles errors reversals largest_swing_program largest_swing_pp'.split())
    for group,ps in [('development',names-new-final),('eleven',new),('eight',final),('eight_without_gsm',final-{'gsm_dec'}),('all',names)]:
        for model in ('ct','cl'):
            def ratios(src):
                return {p:pair(src[p,model,'30'],src[p,model,'38']) for p in sorted(ps)}
            x,y=ratios(ordinary),ratios(rotated)
            reversals=sum((x[p]-1)*(y[p]-1)<0 for p in x)
            top=max(x,key=lambda p:abs(x[p]-y[p]))
            for label,d,src in [('ordinary',x,ordinary),('rotating',y,rotated)]:
                effects=list(d.values())
                def total(k):return sum(int(src[p,model,'38'][k])-int(src[p,model,'30'][k]) for p in d)
                omit=[st.geometric_mean(effects[:i]+effects[i+1:]) for i in range(len(effects))]
                writer.writerow([group,model,label,len(d),pct(st.geometric_mean(effects)),sum(v<1 for v in effects),effects.count(1),sum(v>1 for v in effects),pct(min(omit)),pct(max(omit)),total('cycles'),total('direction_miss'),reversals,top,f'{100*(y[top]-x[top]):+.5f}'])
if __name__=='__main__':
    writer=csv.writer(sys.stdout,lineterminator='\n')
    {'intervention':intervention,'sensitivity':sensitivity}[sys.argv[1]]()
