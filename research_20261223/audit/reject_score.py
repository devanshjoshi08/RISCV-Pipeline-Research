from collections import defaultdict
import csv,statistics,sys
w=int(sys.argv[1]) if len(sys.argv)>1 else 2
data=[]
for model in ('smol','qwen'):
    for stage in ('early','late'):
        rows=list(csv.DictReader(open(f'reject_{model}_{stage}_{w}.csv')))
        assert len(rows)==2560,(model,stage,len(rows))
        blocks=defaultdict(list)
        for r in rows:
            r['panel']=model+'_'+stage
            blocks[r['sid'],r['draw']].append(r)
            for f in r.keys()-{'panel','mode','minGap'}:r[f]=int(r[f])
        assert len(blocks)==256
        for block in blocks.values():
            assert len(block)==len({x['mode'] for x in block})==10 and len(set(x['digest'] for x in block))==1
            assert all(x['kept']>=x['needed'] and x['nonfirst']+1==x['passes'] for x in block)
        data.extend(rows)
cols='needed nonfirst leaf rejected reads firstRows passes kept active probes eager waves firstImpossible terminal'.split()
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['width','panel','mode','requests',*cols,'max','p95','gap','weightedActive','weightedEager'])
for panel in sorted({x['panel'] for x in data})+['pooled']:
    for mode in ['all','prior','plain','firstmass','prior_mass','cond','context','richplain','rich','rich_exact']:
        group=[x for x in data if x['mode']==mode and (panel=='pooled' or panel==x['panel'])]
        cost=lambda col: round(statistics.mean(x['kept']+x[col]/(49152 if x['dim']==576 else 151936)for x in group),5)
        out.writerow([w,panel,mode,len(group),*[sum(x[f] for x in group)for f in cols],max(x['kept'] for x in group),sorted(x['kept'] for x in group)[int(len(group)*.95)],min(float(x['minGap']) for x in group),cost('probes'),cost('eager')])
