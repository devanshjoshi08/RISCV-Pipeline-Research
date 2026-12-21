import statistics,csv,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(key):
    with (root/(key+'.csv')).open() as f:return list(csv.DictReader(f))
def metric(group,width,delay,model,alt):
    diff=[];err=[];ref_err=[]
    for p in sorted(expected):
        def one(m):
            r=data[p,width,delay,m]
            assert int(r['count'])==expected[p]
            return int(r[model])
        a=one(31);b=one(alt);err.append(a);ref_err.append(b)
        diff.append((a-b)*1000/den[p])
    print(group,width,delay,model,alt,len(diff),sum(err),sum(ref_err),sum(err)-sum(ref_err),
          f'{statistics.mean(diff):+.5f}',sum(v<0 for v in diff),diff.count(0),sum(v>0 for v in diff),
          f'{statistics.mean(sorted(diff)[1:]):+.5f}',sep=',')
print('dataset,bits,delay,model,against,n,phase,baseline,difference,dMPKI,wins,ties,losses,without_best')
for group,size in [('rv',26),('spec',20),('late',18)]:
    if group=='rv':
        seq=read('e23/stage23')+read('e23/unseen23')
        den={r['program']:int(r['instructions']) for r in seq}
        expected={r['program']:int(r['conditional']) for r in seq}
    else:
        seq=read(('champ' if group=='spec' else 'e28')+'/manifest')
        assert all(int(r['collisions'])==0 for r in seq)
        expected={r['program']:int(r['conditionals'])-int(r['warmup']) for r in seq}
        den={p:2500000 for p in expected}
    rows=read('e28/'+group+'-cap')
    data={(r['program'],int(r['bits']),int(r['delay']),int(r['mode'])):r for r in rows}
    assert len(expected)==size and len(data)==len(rows)==size*30
    for width in (4096,8128,16192):
        for delay in (0,16):
            for model in ('tage','loop'):
                for alt in [30,32,35,37]:metric(group,width,delay,model,alt)
