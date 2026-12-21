"""Verify actual table target differences and reproduce the user-visible counts."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,hashlib,lzma,struct,sys
if not __debug__:raise RuntimeError('Assertions required')
d=Path(__file__).resolve().parent
names='AcyclicHistory BlurryPath GhistModPath GhistPath23 LocalMod Local ModHist GhistPath72 Bias IMLI Thist'.split()
def gather(root):
    pins={name:digest for digest,name in (r.split() for r in (d.parent/'hashes.txt').read_text().splitlines())}
    for name,digest in pins.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    by_seq={}
    arch=0
    for i,(_,flags,_,_,_,_,_) in enumerate(struct.iter_unpack('<7Q',(root/'timing.bin').read_bytes())):
        if (flags>>32)&255==3:
            by_seq[i]=arch>=400000,(flags>>52)&1
        arch+=(flags>>48)&1
    assert arch==2400000
    pops=struct.iter_unpack('<6Q',(root/'pops.bin').read_bytes())
    vectors=struct.iter_unpack('<3H',(root/'masks.bin').read_bytes())
    hist=Counter()
    for (seq,front,_,taken,n,train),(raw,row,lane) in zip(pops,vectors,strict=True):
        roi,answer=by_seq[seq]
        assert taken==answer and n==raw.bit_count()
        hist[roi,train,taken!=by_seq[front][1],raw,row,lane]+=1
    return ''.join(','.join(str(int(x)) for x in (*k,v))+'\n' for k,v in sorted(hist.items()))
def check(path,body):
    if '--emit' in sys.argv:
        if path.suffix=='.xz':path.write_bytes(lzma.compress(body.encode(),preset=2))
        else:path.write_text(body)
    elif path.suffix=='.xz':assert lzma.decompress(path.read_bytes()).decode()==body,path
    else:assert path.read_text()==body,path
def table(name,rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    check(d/name,buf.getvalue())
    if name=='summary.csv':print(buf.getvalue(),end='')
def audit(body):
    prior=Counter()
    with (d.parent/'joint.csv').open() as f:
        for r in csv.DictReader(f):
            if int(r['callback']):
                prior[r['span'],int(r['train']),int(r['opposite']),int(r['indices_changed'])]+=int(r['count'])
    counts=defaultdict(Counter)
    features=defaultdict(Counter)
    for entry in body.splitlines():
        roi,train,opposite,raw,row,lane,n=map(int,entry.split(','))
        assert n>0 and 0<=roi<=1 and 0<=train<=1 and 0<=opposite<=1
        assert 0<=raw<2048 and row>=0 and lane>=0
        span='roi' if roi else 'warm'
        prior[span,train,opposite,raw.bit_count()]-=n
        target=row|lane
        assert (target&~raw)==0
        for label,yes in [('callbacks',True),('train',train),('train_opposite',train and opposite)]:
            if not yes:continue
            for period in [span,'all']:
                c=counts[period,label]
                c.update(events=n,raw_vector=n*bool(raw),row_vector=n*bool(row),
                         sign_only_vector=n*bool(lane and not row),physical_vector=n*bool(target),
                         alias_vector=n*bool(raw and not target),row_slots=n*row.bit_count(),
                         sign_only_slots=n*(lane&~row).bit_count(),physical_slots=n*target.bit_count(),
                         alias_slots=n*(raw&~target).bit_count())
            if not roi:continue
            for i in range(11):
                bit=1<<i
                features[label,i].update(events=n,raw=n*bool(raw&bit),row=n*bool(row&bit),
                      sign_only=n*bool((lane&~row)&bit),physical=n*bool(target&bit),
                      alias=n*bool((raw&~target)&bit))
    assert not any(prior.values())
    for (period,label),c in counts.items():
        assert c['raw_vector']==c['physical_vector']+c['alias_vector']
        assert c['physical_vector']==c['row_vector']+c['sign_only_vector']
        assert c['physical_slots']==c['row_slots']+c['sign_only_slots']
        if period!='roi':continue
        for k in ['row','sign_only','physical','alias']:
            assert c[k+'_slots']==sum(features[label,i][k] for i in range(11))
    table('summary.csv',[dict(span=p,population=t,**c) for (p,t),c in counts.items()])
    table('features.csv',[dict(population=t,position=i,feature=names[i],rows=4096 if i<9 else 2048,**c)
        for (t,i),c in features.items()])
path=d/'patterns.csv.xz'
args=[Path(a) for a in sys.argv[1:] if a!='--emit']
if args:check(path,gather(*args))
else:assert '--emit' not in sys.argv
audit(lzma.decompress(path.read_bytes()).decode())
