"""Independently reconstruct callback order from ordinary timing, verify FIFO monitors."""
import collections,csv,hashlib,io,json,lzma,struct,sys
from pathlib import Path
if not __debug__: raise RuntimeError('Enable assertions')
d=Path(__file__).resolve().parent
def check(name,text):
    p=d/name
    if '--emit' in sys.argv:p.write_text(text)
    else:assert p.read_text()==text,name
def digest(b):return hashlib.sha256(b).hexdigest()
def observe(directory,reference):
    timing=(directory/'timing.bin').read_bytes()
    log=(directory/'sim.log').read_bytes()
    raw=(directory/'pops.bin').read_bytes()
    assert timing==(reference/'timing.bin').read_bytes()
    assert log==(reference/'sim.log').read_bytes()
    assert b'Read 2400000 instrs' in log
    check('hashes.txt',''.join(digest(b)+'  '+f+'\n' for f,b in [
         ('sim.log',log),('timing.bin',timing),('pops.bin',raw)]))
    fetch=[]
    arch=0
    for i,(pc,flags,_,_,t,_,_) in enumerate(struct.iter_unpack('<7Q',timing)):
        if (flags>>32)&255==3:
            assert (flags>>48)&1
            fetch.append((t&0xffffffff,i,pc,(flags>>52)&1,arch>=400000))
        arch+=(flags>>48)&1
    assert arch==2400000
    last=t>>32
    # Execute in scheduled order, with insertion order breaking ties. At
    # EOF the engine stops dispatching callbacks after the last fetch cycle.
    execute=sorted(b for b in fetch if b[0]<=last)
    hist=collections.Counter()
    for _,_,_,_,roi in fetch:
        hist['roi' if roi else 'warm',0,0,0,0,0,0]+=1
    for a,b,m in zip(fetch[:len(execute)],execute,struct.iter_unpack('<6Q',raw),strict=True):
        seq,front,pc,direction,diff,train=m
        assert (seq,front,pc,direction)==(b[1],a[1],a[2],b[3])
        hist['roi' if b[4] else 'warm',1,int(a[1]!=b[1]),int(a[2]!=b[2]),
             int(a[3]!=b[3]),diff,train]+=1
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow('span,callback,other_id,other_pc,opposite,indices_changed,train,count'.split(','))
    w.writerows((*a,v) for a,v in sorted(hist.items()))
    check('joint.csv',f.getvalue())
def offline():
    counts={k:collections.Counter() for k in ['warm','roi','all']}
    with (d/'joint.csv').open() as f:
        r=csv.reader(f)
        next(r)
        for span,*x in r:
            event,wrong,pc,opp,n,train,m=map(int,x)
            assert 0<=wrong<=event<=1 and 0<=pc<=wrong and 0<=opp<=wrong
            assert 0<=n<=11*wrong and 0<=train<=event and m>0
            for c in [counts[span],counts['all']]:
                c.update(fetched=m*(1-event),callbacks=m*event,other_id=m*wrong,other_pc=m*pc,
                  opposite=m*opp,changed=m*bool(n),train=m*train,train_changed=m*train*bool(n),
                  train_opposite=m*train*opp,train_changed_opposite=m*train*bool(n)*opp)
    data=json.loads(lzma.decompress((d.parent/'pip.json.xz').read_bytes()))['a_int']
    pins={n:v for v,n in (r.split() for r in (d/'hashes.txt').read_text().splitlines())}
    assert pins['sim.log']==digest(data['log'].encode()) and pins['timing.bin']==data['sha']
    assert counts['roi']['fetched']==int(data['control'].split()[1])
    epochs=data['log'].split('EPOCH       Instr')[1].splitlines()[1:8]
    assert counts['warm']['fetched']==int(epochs[0].split()[4])
    assert counts['all']['fetched']==sum(int(r.split()[4]) for r in epochs)
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['span',*counts['all']])
    for k,v in counts.items():w.writerow([k,*v.values()])
    assert counts['all']==counts['warm']+counts['roi']
    check('summary.csv',f.getvalue())
    print(f.getvalue(),end='')
args=[Path(v) for v in sys.argv[1:] if v!='--emit']
if args:observe(*args)
else:assert '--emit' not in sys.argv
offline()
