"""Reconcile independent transfer evidence and decompose paired losses offline."""
from pathlib import Path
from collections import Counter,defaultdict
import lzma,json,csv,io,sys

d=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Assertions required')
read=lambda p:json.loads(lzma.decompress(p.read_bytes()))
values=lambda s: [list(map(int,r.split(','))) for r in s.splitlines()]
rows=lambda p: list(csv.DictReader(io.StringIO(p.read_text())))
labels=read(d/'labels.json.xz')
def save(name,table):
    s=io.StringIO()
    w=csv.DictWriter(s,table[0],lineterminator='\n')
    w.writeheader();w.writerows(table)
    p=d/(name+'.csv')
    if '--emit' in sys.argv:p.write_text(s.getvalue())
    else:assert p.read_text()==s.getvalue(),p
loo=[]
detail=defaultdict(Counter)
for cohort in ['pilot','reserved']:
    src=d.parent/cohort
    summaries={(r['window'],r['policy']):r for r in rows(src/'credit.csv')}
    data=read(src/'observations.json.xz')
    cats=defaultdict(Counter)
    for w,r in sorted(data.items()):
        g=w[2:]
        check=defaultdict(Counter)
        for obs,l in zip(values(r['token']),values(labels.pop(w)),strict=True):
            seq,t,n=obs[:3]
            assert [seq,n]==[l[0],l[2]]
            reason=l[1]
            best=obs[33]
            m,b=obs[26],obs[16]
            assert reason in range(5) and (reason==4)==bool(obs[24])
            for policy,j,k in [('merge',4,3),('longest',2,10)]:
                direct,train,found,gain,same,count,ub=l[k:k+7]
                assert l[k:k+5]==obs[3+5*j:8+5*j]
                assert bool(count)==bool(found) and 0<=gain<=ub<=best
                c=check[policy]
                c.update(expensive=1,ticks=t,best=best,direct=direct,gain=gain,trained=train,found=found,same=same,helped=gain>0)
                state='missing' if not train else 'absent' if not found else 'retained' if same else 'alternate' if gain==best else 'partial' if gain else 'useless'
                c[state]+=1;c[state+'_lost']+=best-gain
                stage=('unseen','no_path_load','all_short','gain_clipped')[reason] if policy=='merge' and not train else state
                for group in [g,'total']:
                    detail[cohort,group,policy,stage].update(events=1,direct=direct,best=best,transferred=gain,
                         loss_vs_best=best-gain,direct_minus_transfer=direct-gain,zero_gain=int(not gain),
                         wins_over_direct=int(gain>direct),repeated=int(count>1),wrong_occurrence=int(ub>gain),
                         occurrence_loss=ub-gain,paired_delta=m-b)
            cats[g].update(ticks=t,merge=m,terminal=obs[6],longest=b,oldest=obs[11],plain=obs[21])
        for name,c in check.items():
            for key,val in summaries[w,name].items():
                if key not in ('window','policy'):assert c[key]==int(val),(w,key,name,c[key],val)
    for x in rows(src/'credit_summary.csv'):
        for key in ('ticks','gain'):
            a=sum(c['ticks' if key=='ticks' else x['policy']] for g,c in cats.items() if x['group'] in (g,'total'))
            if x['policy'] in ('terminal','oldest','plain','merge','longest'):assert a==int(x[key])
    for omitted in ['none',*sorted(cats)]:
        keep=[c for g,c in cats.items() if g!=omitted]
        tot=sum(keep,Counter())
        for p in ('terminal','oldest','longest','plain'):
            diff=tot['merge']-tot[p]
            loo.append(dict(cohort=cohort,omit=omitted,baseline=p,merge=tot['merge'],base=tot[p],
                     delta=diff,ticks=tot['ticks'],delta_pp='%.4f'%(100*diff/tot['ticks']),
                     groups_won=sum(c['merge']>c[p] for c in keep)))
assert not labels
save('leaveout',loo)
save('ledger',[dict(cohort=c,group=g,policy=p,state=s,**v) for (c,g,p,s),v in sorted(detail.items())])
print('Verified',len(detail),'strata and',len(loo),'comparisons')
