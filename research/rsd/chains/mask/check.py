"""Verify all recorded value substitutions and the prespecified rejection gate."""
from pathlib import Path
from collections import Counter,defaultdict
import csv, io, json, lzma, struct, sys

assert __debug__
d=Path(__file__).resolve().parent
write=sys.argv[1:]==['--write']
data=json.loads(lzma.decompress((d/'evidence.json.xz').read_bytes()))
programs=list(csv.DictReader((d.parent/'rv/programs.csv').open()))
assert len(data)==len(programs)==68
def emit(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    if write:(d/name).write_text(f.getvalue())
    assert (d/name).read_text()==f.getvalue()

def result(fn,k,x,other):
    a,b=(other,x) if k else (x,other)
    s=b%32
    if fn==0:return a&b
    if fn==1:return a|b
    if fn==2:return (a*2**s)%2**32
    if fn==3:return a//2**s
    return ((a-(2**32 if a>=2**31 else 0))//2**s)%2**32

def certified_mask(fn,k,other):
    if fn==0:return other
    if fn==1:return (2**32-1)-other
    if k:return 31
    kept=32-(other%32)
    if fn==2:return 2**kept-1
    return 2**32-2**(32-kept)

ops=['and','or','sll','srl','sra']
filters=['tested','unknown','not_one_pending','other_writer','short','forced','eligible']
metrics=['cold','attempts','exact_input','last_result','output','certified','collision',
         'wrong_output','extra_over_input','unique','unique_cert','unique_collision']
labels=filters+metrics+['branch','branch_eligible','branch_unique','branch_lead',
                       'miss','miss_eligible','miss_unique','miss_lead','late','late_eligible','late_unique','late_lead']
def summarize(group,program,n,c):
    return dict(group=group,program=program,instructions=n,**{k:c[k] for k in labels},
                unique_per_k=round(1000*c['unique']/n,7),passes=int(c['unique']*4000>=n))

bytype=defaultdict(Counter)
for name in ['and','or']+[k+'_'+role for k in ops[2:] for role in ('data','count')]:
    bytype[name]=Counter()
rows=[]
for prior in programs:
    prog=prior['program']
    g,fields,payload=data[prog]
    n,=fields[0]
    assert prior['group']==g and n==int(prior['instructions'])
    c=Counter()
    for j,f in enumerate(fields[1:6]):
        assert len(f)==len(filters) and f[0]==sum(f[1:])
        c.update(dict(zip(filters,f)))
    for j,vec in enumerate(fields[6:]):
        assert len(vec)==4 and vec==sorted(vec,reverse=True)
        assert vec[0]==int(prior[['conditional','errors','late'][j]])
        if j:assert all(a>=b for a,b in zip(fields[5+j],vec))
        c.update(dict(zip(labels[4*j+len(filters)+len(metrics):],vec)))
    records=struct.iter_unpack('<14I',bytes.fromhex(payload))
    prev=0
    count=Counter()
    for o,pc,fn,k,gap,x,other,y,trained,guess,prev_y,yguess,m,flag in records:
        assert prev<o<=n and 0<=pc<65536 and pc%4==0
        prev=o
        assert fn<5 and k<=1 and gap>=4 and trained<=1
        assert m==certified_mask(fn,k,other) and m
        if k and fn>=2:
            assert other!=0 and not (fn==4 and other==2**32-1)
        assert y==result(fn,k,x,other) and yguess==result(fn,k,guess,other)
        shape=ops[fn]+(('' if fn<2 else ('_count' if k else '_data')))
        count[fn]+=1
        z=Counter()
        z['cold']=1-trained
        uniq=False
        if trained:
            same=x==guess
            hit=y==yguess
            saved=y==prev_y
            cert=(x&m)==(guess&m)
            assert not same or cert
            assert not cert or hit
            assert cert==hit or (fn>=2 and k)
            uniq=hit and not same and not saved
            z.update(dict(attempts=1,exact_input=same,last_result=saved,output=hit,certified=cert,
                          collision=hit and not cert,wrong_output=not hit,extra_over_input=hit and not same,
                          unique=uniq,unique_cert=uniq and cert,unique_collision=uniq and not cert))
        assert flag==1+int(uniq)
        c.update(z);bytype[shape].update(z)
    assert [count[i] for i in range(5)]==[f[-1] for f in fields[1:6]]
    assert c['attempts']+c['cold']==c['eligible'] and c['output']+c['wrong_output']==c['attempts']
    assert c['unique']==c['unique_cert']+c['unique_collision']
    rows.append(summarize(g,prog,n,c))
emit('programs.csv',rows)
emit('roles.csv',[dict(role=k,eligible=v['cold']+v['attempts'],**{m:v[m] for m in metrics})
                  for k,v in bytype.items()])
top=max(r['unique'] for r in rows)
omit=[r['program'] for r in rows if r['unique']==top]
cohorts=sorted({r['group'] for r in rows})
summary=[]
for group in ['all']+cohorts+['without_'+name for name in omit]:
    sel=[r for r in rows if group=='all' or r['group']==group
         or (group.startswith('without_') and group!='without_'+r['program'])]
    c=Counter()
    for r in sel:
        c.update({k:r[k] for k in labels})
    summary.append(summarize(group,'TOTAL',sum(r['instructions'] for r in sel),c))
    summary[-1]['passes']=sum(r['passes'] for r in sel)
emit('summary.csv',summary)
num=sum(r['passes'] for r in rows)
groups={r['group'] for r in rows if r['passes']}
gate=num>=6 and len(groups)>=2 and all(r['unique']*10000>=r['instructions'] for r in summary[-len(omit):])
print('programs qualifying',num,'cohorts',len(groups),'omitted',omit,'gate',gate)
