import csv,io,sys,lzma,json
from pathlib import Path
d=Path(__file__).resolve().parent
write=sys.argv[1:2]==['--write']
paths=sys.argv[1+int(write):]
assert len(paths)<=1 and (not write or paths)
src=d/'web.json.xz'
if paths:
    data={f.parent.name:f.read_text() for f in Path(paths[0]).glob('*/duration.txt')}
    assert len(data)==4
    if write:src.write_bytes(lzma.compress(json.dumps(data,sort_keys=True).encode()))
else:data=json.loads(lzma.decompress(src.read_bytes()))
logs=json.loads(lzma.decompress((d/'logs.json.xz').read_bytes()))
def read(key):
    log=logs[key]
    ep=log.split('EPOCH       Instr')[1].splitlines()[1:8]
    lines=iter(data.pop(key).splitlines())
    hits={}
    prev=-1
    for i,s in enumerate(ep):
        fields=s.split()
        cycles=0
        for _ in range(int(fields[5])):
            seq,pc,n=map(int,next(lines).split())
            assert n>0 and prev<seq
            prev=seq
            cycles+=n
            if i:hits[seq]=(pc,n)
        assert cycles==int(fields[10])
    assert next(lines,None) is None
    return hits
out=io.StringIO()
w=csv.writer(out,lineterminator='\n')
w.writerow('window type count stock candidate delta stock_ge50 candidate_ge50'.split())
for k in 'ab':
    a,b=[read(k+'_web_'+m) for m in '01']
    for key,ids in [('eliminated',a.keys()-b.keys()),('introduced',b.keys()-a.keys()),('retained',a.keys()&b.keys())]:
        if key=='retained':assert all(a[t][0]==b[t][0] for t in ids)
        z,y=[[r.get(t,(0,0))[1] for t in ids] for r in [a,b]]
        w.writerow([k,key,len(ids),sum(z),sum(y),sum(y)-sum(z),sum(n>=50 for n in z),sum(n>=50 for n in y)])
assert not data
print(out.getvalue(),end='')
if write:(d/'durations.csv').write_text(out.getvalue())
else:assert out.getvalue()==(d/'durations.csv').read_text()
