"""Report program-paired effects and all candidate components. No winner selection."""
import statistics as st,math,csv,sys
from collections import defaultdict
from pathlib import Path
here=Path(__file__).resolve().parent
assert __debug__
def read(p):
    with (here/(p+'.csv')).open() as f:return list(csv.DictReader(f))
def ratio(logs):return math.expm1(st.mean(logs))*100
def fmt(x):return f'{x:+.6f}'
writer=csv.writer(sys.stdout,lineterminator='\n')
def contrasts():
    for rule in ('ordinary','exit','back'):
        yield (rule,'38'),(rule,'30')
        if rule!='ordinary':
            for i in ('30','38'):
                yield (rule,i),('ordinary',i)
            yield (rule,'38'),('ordinary','30')
    for m in ('30','38'):yield ('back',m),('exit',m)
def tag(k):return ''.join(k)
def cases():
    d=defaultdict(dict)
    for k in ('development','back','transfer','transfer_back'):
        for r in read(k):
            g,p=r['cohort'],r['program']
            if g in ('dev','eight'):g='dev26'
            model=r['model']
            t=d[g,model,p]
            key=r['policy'],r['mode']
            assert key not in t
            t[key]=r
    for g in ('dev','eight','new'):
        for s in (g,'extra_'+g):
            for r in read('../run/'+s):
                if r['mode'] not in ('30','38') or r['model'] not in ('ct','cl','lp'):continue
                k='new' if g=='new' else 'dev26'
                entries=d[k,r['model'],r['program']]
                key='ordinary',r['mode']
                assert key not in entries
                entries[key]=r
    for g,m,p in d:
        t=d[g,m,p]
        assert len(t)==6
        assert len(set(tuple(r[k] for k in ('sha256','instructions','conditional','jumps_before_goal')) for r in t.values()))==1
        for (rule,i),r in t.items():
            if rule=='ordinary':continue
            if int(r['direct'])+int(r['protected_alt'])==0:
                for q in ('cycles','direction_miss','memory_recoveries','target_miss'):
                    assert r[q]==t['ordinary',i][q]
    return d
def cycle():
    d=cases()
    writer.writerow('cohort model candidate control n cycle_pct median_pct wins ties losses omit_min_pct omit_max_pct cycles errors mpki target memory decode instructions qualified direct protected_alt'.split())
    for g,n in [('dev26',26),('new',11),('transfer',8),('patterns',12)]:
        for m in (['ct'] if g=='patterns' else ['cl','lp','ct']):
            progs=sorted(p for a,b,p in d if a==g and b==m)
            assert len(progs)==n
            for x,y in contrasts():
                def get(p,k,a):return int(d[g,m,p][a][k])
                def change(k):return sum(get(p,k,x)-get(p,k,y) for p in progs)
                def total(k):return sum(get(p,k,x) for p in progs)
                logs=[math.log(get(p,'cycles',x)/get(p,'cycles',y)) for p in progs]
                omit=[ratio(logs[:i]+logs[i+1:]) for i in range(n)]
                mpki=st.mean((get(p,'direction_miss',x)-get(p,'direction_miss',y))*1000/get(p,'instructions',x) for p in progs)
                writer.writerow([g,m,tag(x),tag(y),n,fmt(ratio(logs)),fmt(st.median([100*math.expm1(z) for z in logs])),
                     sum(z<0 for z in logs),logs.count(0),sum(z>0 for z in logs),fmt(min(omit)),fmt(max(omit)),change('cycles'),
                     change('direction_miss'),fmt(mpki),change('target_miss'),change('memory_recoveries'),change('decode_flushes'),
                     total('instructions'),*([total(k) for k in ('exceptions','direct','protected_alt')] if x[0]!='ordinary' else ['']*3)])
def trace():
    rows=read('traces')
    data=defaultdict(dict)
    rv={r['program']:r for r in read('../transfer/audit')}
    x86={r['program']:r for r in read('../regions/manifest')}
    ref={(r['program'],r['bits'],r['delay'],r['mode']):r for r in read('../regions/middle')}
    for r in rows:
        g,p,b,t=r['group'],r['program'],r['bits'],r['delay']
        z=data[g,b,t,p]
        key=r['policy'],r['mode']
        assert key not in z
        z[key]=r
        if g=='rv': assert r['count']==rv[p]['conditional'] and t=='0'
        else:
            assert g=='x86' and int(r['count'])==int(x86[p]['conditionals'])-int(x86[p]['warmup'])
            if r['policy']=='ordinary':
                assert {k:v for k,v in r.items() if k not in ('group','policy')}==ref[p,b,t,r['mode']]
    assert len(rows)==2196 and len(data)==366 and all(len(t)==6 for t in data.values())
    writer.writerow('group bits delay table candidate control windows programs errors mpki wins ties losses omit_min_mpki omit_max_mpki'.split())
    for g,progs in [('x86',x86),('rv',rv)]:
        for b in ('4096','8128','16192'):
            for delay in (['0','16'] if g=='x86' else ['0']):
                for table in ('tage','loop'):
                    for x,y in contrasts():
                        effects=defaultdict(list);errors=0
                        for p in progs:
                            r=data[g,b,delay,p]
                            diff=int(r[x][table])-int(r[y][table])
                            errors+=diff
                            instructions=int(rv[p]['instructions']) if g=='rv' else 2500000
                            effects[p.split('-')[0] if g=='x86' else p].append(1000*diff/instructions)
                        v=[st.mean(q) for q in effects.values()]
                        assert len(v)==(8 if g=='rv' else 16)
                        omit=[st.mean(v[:i]+v[i+1:]) for i in range(len(v))]
                        writer.writerow([g,b,delay,table,tag(x),tag(y),len(progs),len(v),errors,fmt(st.mean(v)),
                            sum(z<0 for z in v),v.count(0),sum(z>0 for z in v),fmt(min(omit)),fmt(max(omit))])
if __name__=='__main__':{'trace':trace,'cycle':cycle}[sys.argv[1]]()
