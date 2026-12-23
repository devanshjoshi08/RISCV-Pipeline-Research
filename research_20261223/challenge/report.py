from pathlib import Path
import csv,sys,statistics
D=Path(__file__).resolve().parent
def report(file):
    v=list(csv.DictReader(file.open()))
    cases=sorted({r['trace']for r in v})
    def agg(variant,policy,seed=None):
        z=[r for r in v if int(r['variant'])==variant and r['policy']==policy and (seed is None or int(r['seed'])==seed)]
        result={}
        for c in cases:
            t=[r for r in z if r['trace']==c]
            if not t:continue
            result[c]=tuple(statistics.mean(int(r[k])for r in t)for k in ['base','errors','alloc','denied','switched','stale','alias'])
        return result
    def row(g):
        q=[r[0]-r[1] for r in g.values()]
        return round(sum(q)),round(sum(r[0]for r in g.values())),sum(z>0 for z in q),sum(z<0 for z in q),round(statistics.median(q),1),round(sum(q)-max(q)),round(sum(q)-sum(sorted(q)[-2:]))
    print(file.stem,len(cases),'gain, base, wins, losses, median gain, excluding top 1, excluding top 2')
    for v1 in sorted({int(r['variant'])for r in v}):
        print('all32 v',v1,*row(agg(v1,'all32')))
    for p in dict.fromkeys(r['policy']for r in v if r['variant']=='7'):
        print('0-only',p,*row(agg(7,p,0)))
    g=agg(7,'all32')
    ranked=sorted([(round(a[0]-a[1],1),k)for k,a in g.items()])
    print('best/worst',ranked[-4:],ranked[:2])
if __name__=='__main__':
    for p in sys.argv[1:]or ['pip','spec26','server','gtrace_v2']:report(D/(p+'.csv'))
