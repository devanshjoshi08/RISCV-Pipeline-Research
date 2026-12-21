"""Compare stock, equivalent instrumented raw, P2 at W40, marker, and fixed run."""
import csv,sys,json,lzma,re,math,statistics
from pathlib import Path
if not __debug__:raise RuntimeError('enable checks')
here=Path(__file__).resolve().parent
def load():
    if len(sys.argv)>1:
        source=Path(sys.argv[1])
        logs={f.parent.name:f.read_text() for f in sorted(source.glob('*/sim.log'))}
        assert len(logs)==60
        (here/'logs.json.xz').write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode()))
    return json.loads(lzma.decompress((here/'logs.json.xz').read_bytes()))
def read(meta):
    with (here.parents[1]/meta).open() as f:return {r['group']:r for r in csv.DictReader(f)}
def number(text,k):
    hit=re.findall('^'+k+r'\s*=\s*(\d+)\s*$',text,re.M)
    assert len(hit)==1,k
    return int(hit[0])
def parse(log,m,ref):
    assert 'Read 2400000 instrs' in log and number(log,'instructions')==2400000
    assert number(log,'EPOCH COUNT')==7 and number(log,'PERFECT_BRANCH_PRED')==0
    n,errors=map(int,re.search(r'^CondDirect\s+(\d+)\s+(\d+)',log,re.M).groups())
    assert n==int(ref['conditional'])
    epochs=[]
    for i,s in enumerate(log.split('EPOCH       Instr')[1].splitlines()[1:8]):
        r=s.split()
        assert int(r[0])==i and int(r[1])==(400000 if i<6 else 0)
        epochs.append(tuple(int(r[k]) for k in (2,4,5,10)))
    assert len(epochs)==7
    assert epochs[0][1]==int(ref['warmup_conditional'])
    assert tuple(map(sum,zip(*epochs)))==(number(log,'cycles'),n,errors,number(log,'CycWP'))
    measured=tuple(map(sum,zip(*epochs[1:])))
    ctr=[None]*4
    if m!=-1:
        mode,total,*ctr=map(int,re.search('^TC ([0-9 ]+)$',log,re.M)[1].split())
        assert m==mode and n==total and len(ctr)==4
        assert ctr[1]<=ctr[0]<=n and ctr[2]<=n and (m!=0 or ctr[2]==0)
    return epochs,measured,ctr
logs=load()
assert len(logs)==60
pairs={}
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow('group category mode cycles branches misses wrong_path full_loop_confident full_loop_change_vs_tage full_changed full_repeats'.split())
for grp,ref in [('a',read('external/reader.csv')),('b',read('cbp-later/inputs.csv'))]:
    for g in ['int','fp','compress','infra','web','media']:
        for m in [-1,0,1,2,3]:
            ep,measured,ctr=parse(logs[f'{grp}_{g}_{m}'],m,ref[g])
            if m==-1:stock=ep
            if m==0:assert ep==stock,(grp,g)
            pairs[grp,g,m]=measured
            writer.writerow([grp,g,m,*measured,*ctr])
for grp in ['a','b','ab']:
    cases=[(t,g) for t,g,m in pairs if t in grp and m==1]
    for m in (1,2,3):
        test=[pairs[t,g,m] for t,g in cases]
        base=[pairs[t,g,0] for t,g in cases]
        ratios=[r[0]/b[0] for r,b in zip(test,base)]
        delta=sum(r[2]-b[2] for r,b in zip(test,base))
        print(grp,m,f'{100*(statistics.geometric_mean(ratios)-1):+.5f}%',sum(x<1 for x in ratios),ratios.count(1),sum(x>1 for x in ratios),delta,file=sys.stderr)
