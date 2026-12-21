"""Preliminary eligibility ceiling. Process all windows and every RV application."""
import sys,io,gzip,csv,subprocess,hashlib,tempfile
from pathlib import Path
from collections import defaultdict,deque,Counter
here=Path(__file__).resolve().parent
base=here.parents[1]
def sources():
    for group,p in [('old45','tc/second/inputs'),('new9','tc/second/newapps'),('eight','tc/second/finalapps'),('long','tc/cross/apps')]:
        for meta in csv.DictReader((base/p/'manifest.csv').open()):
            yield group,meta['program'],meta
    for group,p in [('early','cbp-time/windows.csv'),('late','cbp-later/inputs.csv')]:
        for meta in csv.DictReader((base/p).open()):
            yield group,meta['group'],meta

def scan(paths):
    dirs=dict(zip(['old45','new9','eight','long','early','late'],paths))
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/'events'
        subprocess.run(['c++','-std=c++17','-O2','-Wall','-Wextra','-Werror',here/'events.cc','-o',exe],check=True)
        for group,name,m in sources():
            rv='program' in m
            buf=(dirs[group]/(name+('.trace' if rv else '.gz'))).read_bytes()
            if not rv:buf=gzip.decompress(buf)
            assert hashlib.sha256(buf).hexdigest()==m['trace_sha256' if rv else 'record_sha256']
            assert len(buf)==(24*int(m['instructions']) if rv else int(m['record_bytes']))
            run=subprocess.run([exe,'rv' if rv else 'cbp'],input=buf,capture_output=True)
            assert run.returncode==0,(group,name,run.stderr)
            n,c,total,ret=map(int,run.stderr.split())
            assert n==int(m['instructions'])
            if 'conditional' in m:assert c==int(m['conditional'])
            if rv:assert ret+total==int(m['jalr_before_goal'])
            events=[(int(i),int(p,16),int(t,16)) for i,p,t in (l.split() for l in run.stdout.splitlines())]
            assert len(events)==total
            for delay in [0,64]:
                warm=0 if rv else 400000
                counts=measure(events,warm,delay)
                assert counts['events']<=total
                yield dict(group=group,program=name,delay=delay,instructions=n-warm,all_returns=ret,**counts)
def measure(events,warm,delay):
    local=defaultdict(list)
    owners={}
    all_local=defaultdict(set)
    pending=deque()
    stats=dict.fromkeys('events last_miss local4_miss local8_miss new_target global32 shared shared_outside8 shared_first'.split(),0)
    for i,pc,dest in events:
        while pending and pending[0][0]+delay<=i:
            _,p,t=pending.popleft()
            q=local[p]
            if t in q:q.remove(t)
            q.insert(0,t)
            del q[8:]
            all_local[p].add(t)
            owners.pop(t,None)
            owners[t]=p
            if len(owners)>32:del owners[next(iter(owners))]
        pending.append((i,pc,dest))
        if i<=warm:continue
        a=local[pc]
        stats['events']+=1
        stats['last_miss']+=not a or a[0]!=dest
        if dest in a[:4]:continue
        stats['local4_miss']+=1
        stats['local8_miss']+=dest not in a
        stats['new_target']+=dest not in all_local[pc]
        if dest not in owners:continue
        stats['global32']+=1
        if owners[dest]==pc:continue
        stats['shared']+=1
        stats['shared_outside8']+=dest not in a
        stats['shared_first']+=dest not in all_local[pc]
    return stats
def check(rows):
    refs={(g,p):r for g,p,r in sources()}
    assert len(refs)==80
    assert [(r['group'],r['program'],r['delay']) for r in rows]==[(g,p,d) for g,p in refs for d in (0,64)]
    totals=defaultdict(Counter)
    for r in rows:
        g,p,d=r['group'],r['program'],r['delay']
        assert r['instructions']==int(refs[g,p]['instructions'])-(400000 if g in ('early','late') else 0)
        assert 0<=r['shared_first']<=r['shared_outside8']<=r['shared']<=r['global32']<=r['local4_miss']<=r['last_miss']<=r['events']
        assert r['shared_first']<=r['new_target']<=r['local8_miss']<=r['local4_miss']
        assert r['shared_outside8']<=r['local8_miss']
        totals[g,d].update({k:v for k,v in r.items() if k not in ('program','delay','group')})
    for d in (0,64):
        passing=[]
        for p in {p for g,p in refs if g=='early'}:
            values=[r for r in rows if r['program']==p and r['group'] in ('early','late') and r['delay']==d]
            if all(r['shared']*20000>r['instructions'] for r in values):passing.append(p)
        print('Delay',d,'pass both windows',sorted(passing))
    return [dict(group=g,delay=d,**v,shared_per_ki=round(1000*v['shared']/v['instructions'],7)) for (g,d),v in totals.items()]
def report(file,table,write):
    buf=io.StringIO()
    w=csv.DictWriter(buf,list(table[0]),lineterminator='\n')
    w.writeheader();w.writerows(table)
    if write:
        with (here/file).open('x') as f:f.write(buf.getvalue())
    else:assert buf.getvalue()==(here/file).read_text()
if __name__=='__main__':
    write=sys.argv[1:2]==['--write']
    args=sys.argv[(2 if write else 1):]
    if args:
        assert len(args)==6
        rows=list(scan(list(map(Path,args))))
    else:
        assert not write
        rows=[{k:v if k in ('program','group') else int(v) for k,v in r.items()} for r in csv.DictReader((here/'programs.csv').open())]
    summary=check(rows)
    report('programs.csv',rows,write)
    report('summary.csv',summary,write)
