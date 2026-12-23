import csv,glob,collections
files=sorted(glob.glob('cohort_*.binary.csv')+glob.glob('cohort_*.beam.csv')+glob.glob('cohort_*.late*.csv'))
assert len(files)==8
rows=[]
for f in files:
    label=f.split('_')[-1].rsplit('.',1)[0]
    with open(f) as fd:
        sub=list(csv.DictReader(fd))
    assert len(sub)==288
    for x in sub:
        x['input']=label
        for k in x.keys()-{'input'}:x[k]=int(x[k])
        assert x['consumed']==x['first']+x['nonfirst']+1
        assert x['consumed']<=x['projected']<=x['nodes']
        assert x['firstProjected']>=x['consumed']
        assert x['lookup']==0 or x['variant']==5
    rows.extend(sub)
rindex={(x['input'],x['tree'],x['mode'],x['variant']):x for x in rows}
for x in rows:
    if x['variant']:
        b=rindex[(x['input'],x['tree'],x['mode'],min(2,x['variant']-1))]
        assert x['projected']<=b['projected']
with open('cohort_summary.csv','w') as fp:
    keys='consumed nonfirst leaf firstProjected firstRounds projected activeParents siblings dots lookup waves'.split()
    w=csv.writer(fp,lineterminator='\n');w.writerow(['input','mode','variant','requests',*keys,'extraRows','mdots','normWork','maxRows'])
    for label in sorted({x['input'] for x in rows})+['early','late','all']:
        for mode in [0,1,2,3]:
            for variant in range(6):
                g=[x for x in rows if (x['input']==label or label=='all' or (label=='early' and '.late' not in x['input']) or (label=='late' and '.late' in x['input'])) and (x['mode']==mode or mode==3) and x['variant']==variant]
                s=lambda k:sum(x[k] for x in g)
                work=sum(x['projected']+(x['dots']+x['lookup'])/(49152 if x['dim']==576 else 151936) for x in g)
                out=[label,mode,variant,len(g),*[s(k) for k in keys],s('projected')-s('consumed'),s('lookup')+s('dots'),round(work,5),max(x['projected'] for x in g)]
                w.writerow(out)
                if mode==3 and label in ['all','early','late']:print(*out)
