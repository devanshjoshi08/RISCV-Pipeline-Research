from pathlib import Path
import statistics as s,csv,sys,collections
here=Path(__file__).resolve().parent
def report(file):
    p=here/file
    if not p.exists():p=p.with_suffix('.csv.tmp')
    groups=collections.defaultdict(lambda:collections.defaultdict(dict))
    ref={(r['graph'],r['orientation']):(r['triangles'],r['hash']) for r in csv.DictReader((here/'native.csv').open())}
    for r in csv.DictReader(p.open()):
        k=(r['graph'],r['orientation']);q=r['variant']
        if q!='scan':assert ref[k]==(r['triangles'],r['hash'])
        groups[k][q][int(r['round'])]={k:int(v) for k,v in r.items() if k not in ('graph','variant')}
    for k,d in groups.items():
        print(k)
        def perf(v,p):return v[p]/v['iters']/v['probes']
        def stats(q,p):return s.median(perf(v,p) for v in d[q].values())
        winners=sorted((stats(q,'cpu_ns'),q) for q in d if q!='scan')
        best=winners[0][1]
        for q,g in d.items():
            s0=stats(q,'cpu_ns');wall=stats(q,'wall_ns');ref0=stats('stamp32','cpu_ns')
            t=g[1];ratio=t['slow']/t['probes']
            spread=max(perf(v,'cpu_ns') for v in g.values())/min(perf(v,'cpu_ns') for v in g.values())
            print(' ',q,'cpu',round(s0,3),'wall',round(wall,3),'gain',round(ref0/s0,3),'spread',round(spread,2),'slow_pct',round(ratio*100,3))
        print(' ', 'winner', best, 'hits', round(100*t['triangles']/t['probes'],3),'probes',t['probes'],'relative_scan',round(stats(best,'cpu_ns')/stats('scan','cpu_ns'),3))
if __name__=='__main__':report(sys.argv[1] if len(sys.argv)>1 else 'member.csv')
