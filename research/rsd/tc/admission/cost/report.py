"""Cross-check standard-cell area and propagate Liberty delay independently of ABC."""
from pathlib import Path
import sys, json, re, csv, gzip
from collections import defaultdict,Counter
from functools import lru_cache
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'synthesis'))
from run import depth,digest
from audit import EXPECTED
from timing import Library
lib=Library(Path('cells.lib'))
assert digest('cells.lef')==EXPECTED
areas={name:Decimal(x)*Decimal(y) for name,x,y in re.findall(
    r'^MACRO (\w+).*?\n\s*SIZE ([.\d]+) BY ([.\d]+) ;',Path('cells.lef').read_text(),re.S|re.M)}

def timing(net,load_ff,slew_ps):
    caps=defaultdict(float)
    groups={}
    graph={}
    for name,p in net['ports'].items():
        for i,b in enumerate(p['bits']):
            if p['direction']=='output':
                caps[b]+=load_ff
            else:
                groups[b]=('h' if name=='h' else 'y' if name=='y' else 'ctrl')
    for cell in net['cells'].values():
        typ=cell['type']
        ins=lib.cell(typ)[0]
        conn={k:v[0] for k,v in cell['connections'].items()}
        for k,c in ins.items(): caps[conn[k]]+=c
        pin,=set(conn)-set(ins)
        graph[conn[pin]]=typ,conn
    outside,over=set(),set()
    @lru_cache(None)
    def trace(b):
        ret={}
        if b in ('0','1'): return ret
        if b in groups:
            typ='BUF_X1'
            data={'A':{(groups[b],edge):(0,slew_ps/1000) for edge in (0,1)}}
        else:
            typ,conn=graph[b]
            data={k:trace(conn[k]) for k in lib.cell(typ)[0]}
        _,lim,arcs=lib.cell(typ)
        if caps[b]>lim: over.add(b)
        for pin,ip,op,dt,tt in arcs:
            for (grp,pol),(a,s) in data[pin].items():
                if pol!=ip: continue
                if not (dt[0][0]<=s<=dt[0][-1] and dt[1][0]<=caps[b]<=dt[1][-1]): outside.add(b)
                old,old_s=ret.get((grp,op),(-1,0))
                ret[grp,op]=max(old,a+dt[2](s,caps[b])),max(old_s,tt[2](s,caps[b]))
        return ret
    result=defaultdict(list)
    for b in net['ports']['q']['bits']:
        for (grp,_),(t,_) in trace(b).items():
            result[grp].append(t*1000)
    return dict(load_ff=load_ff,slew_ps=slew_ps,
        **{g+'_ps':f'{max(result[g]):.2f}' if result[g] else '' for g in ('h','y','ctrl')},
        total_ps=f'{max(max(v) for v in result.values() if v):.2f}',
        outside=len(outside),overload=len(over))

log=Path('mapping.log').read_text()
assert log.count('SAT proof finished - no model found: SUCCESS!')==14
parts=re.split(r'^==== (\w+) ====$',log,flags=re.M)
assert len(parts)==27
rows=[]
sensitivity=[]
for name,segment in zip(parts[1::2],parts[2::2]):
    net=json.loads(Path(name+'.json').read_text())['modules']['detector']
    nums=Counter(c['type'] for c in net['cells'].values())
    area=sum(areas[k]*n for k,n in nums.items())
    abc=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Area =\s*([.\d]+).*Delay =\s*([.\d]+) ps',segment)
    assert sum(nums.values())==int(abc[1]) and abs(Decimal(abc[2])-area)<Decimal('.011')
    stat=Decimal(re.search(r'Chip area for module.*?:\s*([.\d]+)',segment)[1])
    assert stat==area and 'SAT proof finished' in segment
    row=dict(name=name,gates=sum(nums.values()),levels=depth(net),um2=f'{area:.3f}',abc_ps=abc[3])
    for load,slew in [(4,10),(1,10),(16,10),(4,5),(4,30)]:
        result=timing(net,load,slew)
        sensitivity.append(dict(name=name,**result))
        if (load,slew)==(4,10): rows.append(dict(**row,**result))
for filename,records in [('cost.csv',rows),('sweep.csv',sensitivity)]:
    with open(filename,'w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
Path('mapping.log.gz').write_bytes(gzip.compress(log.encode(),mtime=0))
