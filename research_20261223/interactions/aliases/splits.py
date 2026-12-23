#!/usr/bin/env python3
from run import cases
import collections,pathlib,csv,sys,struct,lzma
base=pathlib.Path(__file__).resolve().parent
ids={int(r['id']):(r['name'],int(r['parent']),int(r['read_mask']),int(r['write_mask'])) for r in csv.DictReader(open(base/'gpr.csv'))}
def scan(path,name):
    regs=[[(-1,0,0)]*8 for _ in range(19)]
    events=collections.Counter();first={};info=[]
    with lzma.open(path,'rb') as f:data=f.read(1000000*64)
    for n,(pc,b,t,ds,ss,wr,rd) in enumerate(struct.iter_unpack('<QBB2s4sQ8xQ24x',data)):
        for x in ss:
            if x not in ids:continue
            label,j,mask,_=ids[x]
            if mask in (1,2):continue
            items=list(dict.fromkeys(regs[j][:mask.bit_count()]))
            if len(items)==1 or n<150000:continue
            key=(pc,label,tuple((a[1],a[2]) for a in items));events[key]+=1
            if key not in first:first[key]=n
        for x in ds:
            if x not in ids:continue
            _,j,_,mask=ids[x]
            if x==6 and (b or wr or rd):continue
            for k in range(8):
                if mask>>k&1:regs[j][k]=(n,pc,x)
    print(name,sum(events.values()),len(events))
    for key,count in events.most_common(5):
        pc,label,writers=key
        print(' ',count,hex(pc),label,'←',*[hex(p)+'_'+str(ids.get(i,['unknown'])[0]) for p,i in writers],first[key])
    if events and len(sys.argv)==2:
        at=first[events.most_common()[0][0]]
        start=at-16
        for n,(pc,b,t,ds,ss,wr,rd) in enumerate(struct.iter_unpack('<QBB2s4sQ8xQ24x',data[start*64:(at+8)*64]),start):
            def labels(q):return '+'.join(str(ids.get(x,[x])[0]) for x in q if x)
            print(n,hex(pc),labels(ds),'←',labels(ss),f'branch={t}' if b else 'load' if rd else 'store' if wr else '')
for f,n in cases('spec17'):
    if n in sys.argv[1:]:scan(f,n)
