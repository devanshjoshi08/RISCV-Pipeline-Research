"""Reconcile callback pairs and compare training at execution with retirement."""
import sys,csv,json,hashlib,lzma,statistics
from collections import Counter,defaultdict
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import read,report,groups
write=len(sys.argv)==3 and sys.argv[1]=='--write'
assert write or len(sys.argv)==1
counts={} if write else json.loads((d/'identity.json').read_text())
rows=[];summary=[]
evidence={n:read(d/(name+'.json.xz')) for n,name in [('retire','retire'),('execute','both')]}
for p,letter in [('pilot2','A'),('reserved2','B')]:
    out=defaultdict(Counter)
    for r in csv.DictReader((d.parent/p/'runs.csv').open()):
        w=r['window']
        for mode in ['execute','retire']:
            h=evidence[mode].pop(w)
            log=h['log']
            k=mode+'_'+w
            if write:
                loc=Path(sys.argv[-1])/'modern'/(mode+letter)/w
                assert log==(loc/'sim.log').read_text()
                assert hashlib.sha256((loc/'timing.bin').read_bytes()).hexdigest()==h['sha']
                counts[k]=list(map(int,(loc/'identity.txt').read_text().split()))
            issued,trained,pending,peak=counts[k]
            assert issued==int(r['all_cond'])==trained+pending and 0<=pending<=peak<=1024
            table=log.split('EPOCH       Instr')[1].splitlines()[1:8]
            assert len(table)==7 and 'IDIOT size:' not in log and 'Perceptron size: 310110' in log
            for j,line in enumerate(table):assert int(line.split()[1])==400000*(j<6)
            cycles,conditional,errors,charge=[sum(int(line.split()[i]) for line in table[1:]) for i in (2,4,5,10)]
            assert conditional==int(r['conditional']) and len(h['misses'].splitlines())==errors
            assert list(map(int,h['control'].split()))==[int(r['pieces']),conditional,errors,charge]
            assert sum(int(line.split(',')[-1]) for line in h['misses'].splitlines())==charge
            stats=Counter(cycles=cycles,errors=errors,charge=charge,issued=issued,trained=trained,pending=pending)
            rows.append(dict(profile=p,window=w,mode=mode,**stats,peak=peak,sha256=h['sha']))
            for g in [w[2:],'total']:
                aggregate=out[g,mode];aggregate.update(stats);aggregate['peak']=max(aggregate['peak'],peak)
    for g in groups+['total']:
        x=out[g,'execute'];y=out[g,'retire']
        summary.append(dict(profile=p,group=g,ex_cycles=x['cycles'],ret_cycles=y['cycles'],ex_errors=x['errors'],ret_errors=y['errors'],
                ex_peak=x['peak'],ret_peak=y['peak'],ex_pending=x['pending'],ret_pending=y['pending'],
                delta_cycles=y['cycles']-x['cycles'],delta_errors=y['errors']-x['errors'],delta_charge=y['charge']-x['charge']))
    s=summary[-1]
    for mode in ['ex','ret']:
        mult=1 if mode=='ex' else -1
        den=s['ret_cycles'] if mode=='ex' else s['ex_cycles']
        wins=sum(out[g,'retire']['cycles']*mult>out[g,'execute']['cycles']*mult for g in groups)
        print(p,mode,'improves',wins,'categories, passes?',wins>=4 and 400*mult*s['delta_cycles']>=den)
assert len(counts)==len(rows)==36 and not any(evidence.values())
if write:(d/'identity.json').write_text(json.dumps(counts,indent=1,sort_keys=True)+'\n')
report(d/'training.csv',rows,write)
report(d/'timing.csv',summary,write)
