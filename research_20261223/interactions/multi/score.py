"""Aggregate stock reader witness counts and compare timing perturbations."""
import csv,sys
from pathlib import Path
from collections import defaultdict,Counter
here=Path(__file__).resolve().parent
def records(p):
    return list(csv.DictReader((here/p).open()))
def census():
    data=records('all.csv')
    early={(r['name'],r['region']):r for r in records('probe.csv')}
    manifests={}
    for origin in ['cbp','cbp_extra']:
        for r in records('../../inputs/'+origin+'_windows.csv'):
            name=Path(r['path']).stem
            assert name not in manifests
            manifests[name]=origin
    assert len(data)==2*len(manifests)==144
    for r in data:
        if r['name'].endswith('_0'):
            old=early.pop((r['name'],r['region']))
            assert all(r[k]==v for k,v in old.items())
    assert not early
    for label,subset in (
        ('all',data),('audit',[r for r in data if manifests[r['name']]=='cbp']),
        ('initial',[r for r in data if r['name'].endswith('_0')])):
        counts=Counter()
        for row in subset:
            counts.update({k:int(v) for k,v in row.items() if k not in {'name','region'}})
        assert counts['self']==counts['selfGprBase']+counts['selfVecLoad']+counts['selfAlu']
        assert counts['dropVec']==counts['dropOutput']
        assert counts['dropLoad']==counts['dropReg']
        assert counts['missing']==counts['fraction']
        assert not counts['duplicate'] and not counts['zero'] and not counts['omitted']
        if label=='audit':assert counts['missing']==12925
        print(label,' '.join(f'{k}={counts[k]}' for k in ['records','pieces','missing','missingBytes','dropReg','dropOutput','twoZero','stale','knownLow','staleStores','self','selfGprBase','selfVecLoad','selfAlu']))
def compare(p):
    rows=records(p)
    allrows=defaultdict(dict)
    old=records('slow.csv')
    ext=records('../../audit/crack_results.csv')
    for row in rows:
        name=row['name'];profile=row['profile'];config=row['config'];trial=(int(row['crack']),int(row['mode']))
        group=allrows[(profile,config,name)]
        assert trial not in group
        group[trial]=row
        if config=='default' and trial==(0,0):
            for ref in ext:
                if ref['profile']==profile and ref['input_sha256']==row['sha256'] and ref['policy']=='0':
                    for col in ['uops','instructions','cycles','roi_start_fetch','roi_cycles','charge','step_extension','misses','cond','loads']:assert row[col]==ref[col],(name,col,row[col],ref[col])
        if p=='timing.csv':
            for ref in old:
                if all(ref[k]==row[k] for k in ['name','profile','config','crack','mode']):assert row==ref
    for group,results in allrows.items():
        ref=next(iter(results.values()))
        cy=int(ref['roi_cycles']);miss=int(ref['misses'])
        print(*group,cy,miss,end=' ')
        for trial,r in results.items():
            if r==ref:continue
            if 'pinned_misses' in r:assert int(r['misses'])==miss and r['pinned_misses']==ref['pinned_misses']
            print('%d:%d %+6.3f%%(%+d)'%(*trial,100*(int(r['roi_cycles'])/cy-1),int(r['misses'])-miss),end=' ')
        if (2,23) in results and (2,55) in results:
            before,after=results[(2,23)],results[(2,55)]
            print('barrier %+.4f%%'%(100*(int(after['roi_cycles'])/int(before['roi_cycles'])-1)),end=' ')
        print()
if __name__=='__main__':
    census()
    for p in (sys.argv[1:] or ['timing.csv']):
        compare(p)
