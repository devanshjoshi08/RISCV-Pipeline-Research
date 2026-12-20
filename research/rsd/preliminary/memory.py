"""Paired interventions on RSD load scheduling using the exact 24-call sorting ROM."""
from pathlib import Path
import csv,hashlib,subprocess as sp,sys,re,concurrent.futures as f
proc=Path(sys.argv[1]).resolve()/'Processor'
r24=Path(sys.argv[2]).resolve()
work=Path(sys.argv[3]).resolve()
work.mkdir(exist_ok=True,parents=True)
read_only=sys.argv[4:]==['--read-existing']
settings={'first':None,'frozen':[],'pin455_':[455],'pin512_':[512],'combo0_':[512,452],'combo1_':[512,452,455]}
with (r24/'runs.csv').open() as data:
    base={int(r['history']):r for r in csv.DictReader(data) if r['calls']=='24' and r['program']=='sort' and r['reread']=='0'}
def measure(job):
    mode,h=job
    d=work/f'md{mode}{h}'
    vals=settings[mode]
    frozen=int(vals is not None)
    preset=(vals or [])+[-1]*(4-len(vals or []))
    flags=[f'+{c}M={v}' for c,v in zip('ABCD',preset)]
    source=r24/f'sort_24_{h}_0'
    if not read_only:
        d.mkdir(exist_ok=True)
        (d/'code.hex').write_bytes((source/'code.hex').read_bytes())
        with (d/'sim.log').open('w') as stream:
            sp.run([proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',f'+HBITS={h}','+REREAD=0',f'+FIXEDMD={frozen}',*flags,'+MAX_TEST_CYCLES=8000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=proc/'Src',stdout=stream,stderr=sp.STDOUT,check=True)
    assert hashlib.sha256((d/'code.hex').read_bytes()).hexdigest()==base[h]['hex_sha256']
    log=(d/'sim.log').read_text()
    assert 'Simulation result: pc_goal' in log and f'PROBE bits {h} reread 0' in log
    assert f'MDMODE {frozen} PRESET ' + ' '.join(map(str,preset)) in log
    assert (d/'reg.out.hex').read_bytes()==(source/'reg.out.hex').read_bytes()
    def val(name):return int(re.search(re.escape(name)+r':\s*(\d+)',log).group(1))
    assert val('Num of committed RISC-V-ops')==int(base[h]['instructions'])
    cyc=val('Elapsed cycles')
    events=[(int(t),int(index)) for t,index in re.findall(r'MD_EVENT (\d+) index (\d+)',log)]
    marks=[(int(t),int(n)) for t,n in re.findall(r'MARKER \w+ (\d+) (\d+)',log)]
    assert len(marks)==48
    desc='adaptive' if not frozen else 'fixed-'+('_'.join(map(str,vals)) or 'empty')
    windows=[]
    for i,(a,b) in enumerate(zip(marks[::2],marks[1::2]),1):
        assert b[1]-a[1]==218535
        windows.append(dict(memory=desc,history=h,iteration=i,cycles=b[0]-a[0],start=a[0],end=b[0]))
    if not frozen:
        assert cyc==int(base[h]['cycles']) and [i for t,i in events]==[512,452,455]
    ev=' '.join(f'{idx}@{time}' for time,idx in events) if not frozen else ''
    row=dict(memory=desc,history=h,cycles=cyc,instructions=val('Num of committed RISC-V-ops'),branch_recoveries=val('Num of branch prediction misses'),decode_flushes=val('Num of branch prediction misses detected on decode'),memory_recoveries=val('Num of memory dependency prediction misses'),training_events=ev)
    return row,windows
def export(name,rows):
    with (work/name).open('w') as data:
        w=csv.DictWriter(data,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
with f.ThreadPoolExecutor(5) as pool:
    res=list(pool.map(measure,[(m,h) for m in settings for h in [10,6]]))
rows=[r[0] for r in res]
export('memory.csv',rows)
export('memory-windows.csv',[w for r,ws in res for w in ws])
for a,b in zip(rows[::2],rows[1::2]):
    print(a['memory'],a['cycles'],b['cycles'],'%+.3f%%' % (100*(b['cycles']/a['cycles']-1)))
