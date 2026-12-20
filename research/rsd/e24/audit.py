"""Independent checks of SV, DPI events, prior E23 runs and RV32 branch streams."""
import csv,subprocess,sys,struct,re,bisect
from collections import defaultdict
from pathlib import Path
if not __debug__:raise ValueError('checks required')
repo=Path(__file__).resolve().parents[1]
root,out,old,extra,extended,unseen=map(Path,sys.argv[1:7])
out.mkdir()
def read(f):
    with f.open() as d:return list(csv.DictReader(d))
programs=[];sites=[]
for stage,anchor in [('rtlunseen','unseen23'),('rtlorig','stage23'),('rtlinputB','inputB')]:
    src=root/stage
    reference={(r['program'],r['mode']):r for r in read(repo/'e23'/(anchor+'.csv')) if r['mode'] in ('30','31')}
    rows=read(src/'summary.csv')
    assert len(rows)==len(reference)
    for r in rows:
        key=r['program'],r['mode']
        assert r==reference.pop(key),key
        name,variant=key
        group=('unseen' if stage=='rtlunseen' else 'pair-b' if stage=='rtlinputB' else 'ext' if (extended/(name+'.elf')).exists() else 'old')
        inputs,branchroot={'unseen':(unseen,'trace-unseen'),'pair-b':(extended/'pair-b','trace-pair-b'),'old':(old if (old/(name+'.elf')).exists() else extra,'trace0'),'ext':(extended,'exttrace')}[group]
        srcdir=src/(name+'_ct'+variant)
        log=(srcdir/'sim.log').read_text()
        assert 'Simulation result: pc_goal' in log
        assert 'prediction mismatch' not in log and 'Assertion failed' not in log
        reads=int(re.search(r'^E24_COUNTS (\d+)$',log,re.M)[1])
        assert reads==int(r['reads'])==2*int(r['cycles'])
        locations={}
        for line in subprocess.check_output(['riscv64-elf-nm','-n',inputs/(name+'.elf')],text=True).splitlines():
            m=re.fullmatch(r'([0-9a-fA-F]+) [tT] (.+)',line)
            if m:locations[int(m[1],16)]=m[2]
        addrs=sorted(locations)
        def fn(pc):
            k=bisect.bisect_right(addrs,pc)-1
            return locations[addrs[k]] if k>=0 else 'boot'
        data=defaultdict(lambda:[0]*6)
        instr=struct.iter_unpack('<IIB',(root/branchroot/(name+'.br')).read_bytes())
        probe=re.finditer(r'^SITE (\d+) (\d+) ([01]) ([01])$',log,re.M)
        for event,match in zip(instr,probe,strict=True):
            pc,h,pred,actual=map(int,match.groups())
            assert (pc,actual)==(event[0],event[2])
            # A full extended state has a period-2 suffix and matching high marker.
            periodic=((h^(h>>2))&0xfffff)==0
            rich=variant=='31' and periodic and ((h>>29)&1)==((h>>1)&1)
            active=rich and ((h>>22)&127)!=((h&3)*0x55&127)
            a=data[pc];a[0]+=1;a[1]+=pred!=actual;a[2]+=periodic;a[3]+=rich;a[4]+=active;a[5]+=active and pred!=actual
        agg=[sum(col) for col in zip(*data.values())]
        assert agg[:2]==[int(r['conditional']),int(r['direction_miss'])]
        for pc,v in sorted(data.items()):sites.append([stage,name,variant,hex(pc),fn(pc),*v])
        programs.append([stage,name,variant,reads,*agg])
    assert not reference
print(len(programs),'jobs',sum(r[3] for r in programs),'DPI comparisons',sum(r[4] for r in programs),'RV32 conditional events')
for records,stem,cols in [(sites,'sites','pc symbol'),(programs,'programs','comparisons')]:
    with (out/(stem+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('group program mode '+cols+' count misses suffix full phase phase_miss').split())
        w.writerows(records)
