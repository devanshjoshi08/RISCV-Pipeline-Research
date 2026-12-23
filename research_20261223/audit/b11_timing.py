"""Compare absolute timing sensitivity versus ~48 avoided misses per 1.6 M instructions."""
from collections import Counter,defaultdict
from statistics import median
from b11 import *
def rows(name):
    return list(csv.DictReader((HERE/name).open()))
def values(r):
    return {k:int(v)for k,v in r.items() if k not in('mode','seed','trace','input_sha256','stream_hash')}
def analyze():
    trials=rows('b11_base.csv')+rows('b11_member1.csv')+rows('b11_keys.csv')
    budget=rows('b11_budget.csv')
    assert len(trials)==96 and len(budget)==48
    a={(r['trace'],r.get('seed','native'),r['mode']):values(r)for r in trials}
    b={(r['trace'],r['mode']):values(r)for r in budget}
    name=[f'{p}_{m}_0'for m in range(2)for p in DOMAINS]
    out=[]
    for t in name:
        seeds=('native','0','1')
        p=[a[t,s,'plain']for s in seeds];q=[a[t,s,'opposite']for s in seeds]
        full,small,compact,vs=[b[t,k]for k in ('full','small','compact','compact_full')]
        assert all(p[0][k]==full[k]for k in('branches','errors','cycles','start','recomputed','written','verified'))
        for base,x in ((full,small),(small,compact),(full,vs)):
            assert x['net']==base['errors']-x['errors']==x['saved']-x['lost']
            assert x['cycles_saved']==base['cycles']-x['cycles']
            assert x['saved_charge']-x['lost_charge']+x['shared_charge_diff']==base['charge']-x['charge']
            assert x['verified']==x['concurrent']+x['cycles_with_callbacks']or x is small
        assert compact['matches']+compact['false_reject']-compact['missed_reject']==compact['filtered']
        def span(x,k):return max(r[k]for r in x)-min(r[k]for r in x)
        def signs(x,k):return int(min(r[k]for r in x)<0<max(r[k]for r in x))
        out.append(dict(trace=t,base=full['cycles'],errors=full['errors'],base_span=span(p,'cycles'),base_miss_span=span(p,'errors'),pair_span=span(q,'cycles_saved'),pair_miss_span=span(q,'net'),paired_invert=signs(q,'cycles_saved'),error_invert=signs(q,'net'),
          expected_med=48*full['charge_med'],expected_avg=round(48*full['charge']/full['errors']),expected_cap=round(48*full['charge64']/full['errors']),longest=full['max_charge'],native=q[0]['cycles_saved'],key0=q[1]['cycles_saved'],key1=q[2]['cycles_saved'],
          small=small['net'],compact=compact['net'],balanced=vs['net'],net_cycles=vs['cycles_saved'],saved_stall=vs['saved_charge'],lost_stall=vs['lost_charge'],stall_diff=vs['saved_charge']-vs['lost_charge'],shared_diff=vs['shared_charge_diff'],cap64=vs['saved64']-vs['lost64'],peak_pos=vs['biggest_win'],peak_neg=vs['biggest_loss']))
    return out,b
if __name__=='__main__':
    records,br=analyze()
    writer=csv.DictWriter(sys.stdout,fieldnames=records[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(records)
    for k in ('base_span','base_miss_span','pair_span','pair_miss_span','expected_med','expected_avg','expected_cap'):
        print(k,'median',median(r[k]for r in records),'total',sum(r[k]for r in records),file=sys.stderr)
    for k in ('base_span','pair_span'):
        for c in ('expected_med','expected_avg','expected_cap'):print(k,c,sum(r[k]>=r[c]for r in records),file=sys.stderr)
    for k in ('paired_invert','error_invert'):print(k,sum(r[k]for r in records),file=sys.stderr)
    for col in ('full','small','compact','compact_full'):
        for member in ('0','1','*'):
            data=[r for(t,m),r in br.items()if m==col and(member=='*'or t.split('_')[1]==member)]
            sums=Counter()
            for r in data:sums.update(r)
            print(member,col,*[k+'='+str(sums[k])for k in ('errors','cycles','saved','lost','net','cycles_saved','charge','saved_charge','lost_charge','shared_charge_diff','saved64','lost64')],file=sys.stderr)
            if col=='compact':
                print('  ',*[k+'='+str(sums[k])for k in ('filtered','matches','false_reject','missed_reject','verified','pc_hits','pc_alias','pc_evictions','concurrent','multiple_live','same_set','same_pc')],max(r['max_callbacks']for r in data),max(r['peak_pending']for r in data),file=sys.stderr)
