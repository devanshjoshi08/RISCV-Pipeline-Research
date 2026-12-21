"""Cell area ownership and separate ideal-wire Liberty checks on the mapped files."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
from measure import HERE, JOBS

sys.path.insert(0,str(HERE.parents[2]/'synthesis'))
from timing import Library,table

clock_slew=.010
lib=Library(Path('cells.lib'))
areas={t:Decimal(w)*Decimal(h) for t,w,h in re.findall(
    r'^MACRO (\w+).*?\n\s*SIZE ([.\d]+) BY ([.\d]+) ;',Path('cells.lef').read_text(),re.M|re.S)}
ff = lib.text['DFF_X1']
parts = re.split(r'^\tpin \((\w+)\) \{',ff,flags=re.M)
pins = dict(zip(parts[1::2],parts[2::2]))
d_cap, ck_cap = [float(re.search(r'\bcapacitance\s*:\s*([.\d]+)',pins[p])[1]) for p in ['D','CK']]
max_q=float(re.search(r'max_capacitance\s*:\s*([.\d]+)',pins['Q'])[1])
cq={key:table(body) for key,body in re.findall(r'(\w+)\(Timing_7_7\) \{([^}]+)',pins['Q'])}
log=Path('map.log').read_text()
sections=re.split(r'^==== (\w+) ====$',log,flags=re.M)
reports=dict(zip(sections[1::2],sections[2::2]))
assert list(reports)==[n for _,_,n in JOBS]


def setup_table(text):
    x,y,*values=[[float(t) for t in row.split(',')] for row in re.findall(r'"([0-9,.eE+-]+)"',text)]
    assert len(x)==len(y)==len(values)==3 and all(len(row)==3 for row in values)
    def get(a,b):
        i,j=int(a>x[1]),int(b>y[1])
        u,v=(a-x[i])/(x[i+1]-x[i]),(b-y[j])/(y[j+1]-y[j])
        return ((1-u)*((1-v)*values[i][j]+v*values[i][j+1])+
                u*((1-v)*values[i+1][j]+v*values[i+1][j+1]))
    for i,a in enumerate(x):
        for j,b in enumerate(y):
            assert abs(get(a,b)-values[i][j])<1e-12
    return x,y,get


setup={key:setup_table(body) for key,body in re.findall(r'(\w+)_constraint\(Setup_3_3\) \{([^}]+)',pins['D'])}
assert sorted(setup)==['fall','rise']


def emit(filename,rows):
    with Path(filename).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def analyze(module,width,name):
    net=json.loads(Path(name+'.json').read_text())['modules']['mapped_'+name]
    ports=net['ports']
    comb,ends,rows,inputs={},{},{},{}
    load=defaultdict(float)
    mapped=Counter(x['type'] for x in net['cells'].values())
    if module=='RegFile':
        for i in range(32):
            for j,b in enumerate(net['netnames'][f'mem[{i}]']['bits']):
                rows[b]=f'mem[{i}][{j}]'
    outputs={}
    for port,desc in ports.items():
        for j,b in enumerate(desc['bits']):
            if desc['direction']=='input':
                inputs[b]=(port,f'{port}[{j}]')
            else:
                load[b]+=4
                outputs[b]=f'{port}[{j}]'
    for cell in net['cells'].values():
        typ=cell['type']
        con={p:bits[0] for p,bits in cell['connections'].items()}
        if typ=='DFF_X1':
            q=con['Q']
            assert q in rows or q in outputs
            ends[q]=con['D']
            load[con['D']]+=d_cap
            load[con['CK']]+=ck_cap
            continue
        caps,_,_=lib.cell(typ)
        out,=set(con)-set(caps)
        for p,cap in caps.items():
            load[con[p]]+=cap
        comb[con[out]]=typ,con
    assert len(ends)==mapped['DFF_X1']==width*(33 if rows else 1)
    assert len(comb)+len(ends)==len(net['cells'])
    overloaded,extrap,slow=set(),set(),set()
    support=defaultdict(set)
    users=defaultdict(set)
    def lookup(item,bit,slew,cap):
        x,y,fn=item
        if not (x[0]<=slew<=x[-1] and y[0]<=cap<=y[-1]):
            extrap.add(bit)
        return fn(slew,cap)

    @lru_cache(None)
    def visit(bit):
        if bit in ends:
            group='row_Q' if bit in rows else ('output_Q' if rows else 'live_Q')
            pin=rows.get(bit,outputs.get(bit))
            if load[bit]>max_q: overloaded.add(bit)
            states={}
            for pol,edge in enumerate(('fall','rise')):
                a=lookup(cq['cell_'+edge],bit,clock_slew,load[bit])
                s=lookup(cq[edge+'_transition'],bit,clock_slew,load[bit])
                states[group,pol]=(a,s,pin,0)
                if s>.198535: slow.add(bit)
            return states
        if bit in inputs:
            group,pin=inputs[bit]
            typ='BUF_X1'
            states={'A':{(group,j):(0.,.010,pin,-1) for j in (0,1)}}
        else:
            typ,con=comb[bit]
            states={pin:visit(con[pin]) for pin in lib.cell(typ)[0]}
        result={}
        caps,maxcap,arcs=lib.cell(typ)
        if load[bit]>maxcap: overloaded.add(bit)
        for pin,pol,outpol,delay,trans in arcs:
            for (group,e),(a,s,start,depth) in states[pin].items():
                if pol!=e: continue
                t=a+lookup(delay,bit,s,load[bit])
                slew=lookup(trans,bit,s,load[bit])
                if slew>.198535: slow.add(bit)
                old,old_s,old_pin,old_n=result.get((group,outpol),(-1,0,'',0))
                result[group,outpol]=(max(old,t),max(old_s,slew),start if t>old else old_pin,
                                      depth+1 if t>old else old_n)
                support[bit].add(group)
        return result

    def mark(b,group):
        if b not in comb or group in users[b]: return
        users[b].add(group)
        typ,con=comb[b]
        for p in lib.cell(typ)[0]:
            mark(con[p],group)

    paths=defaultdict(list)
    for q,d in ends.items():
        dst='row_D' if q in rows else ('output_D' if rows else 'live_D')
        pin=rows.get(q,outputs.get(q))
        mark(d,dst)
        for (src,e),(a,s,start,n) in visit(d).items():
            extra=lookup(setup[('fall','rise')[e]],d,s,clock_slew)
            paths[src,dst].append((a+extra,a,extra,start,pin,n))
        if q in outputs:
            for (src,e),(a,s,start,n) in visit(q).items():
                paths[src,'port'].append((a,a,0,start,pin,n))
    assert len(users)==len(comb)
    part=Counter()
    for b,(typ,_) in comb.items():
        if not rows:
            key='live'
        elif len(users[b])>1:
            key='shared'
        elif users[b]=={'output_D'}:
            key='read'
        elif support[b] <= {'IN_waddr','IN_we'}:
            key='decode'
        else:
            assert users[b]=={'row_D'}
            key='write'
        part[key]+=areas[typ]
    path_rows=[]
    for (src,dst),values in sorted(paths.items()):
        total,a,extra,start,pin,depth=max(values)
        path_rows.append(dict(design=name,source=src,destination=dst,ps=f'{total*1e3:.2f}',
                              arrival_ps=f'{a*1e3:.2f}',setup_ps=f'{extra*1e3:.2f}',
                              start=start,end=pin,comb_depth=depth))
    area=sum(areas[t]*k for t,k in mapped.items())
    assert area==sum(part.values())+len(ends)*areas['DFF_X1']
    assert area==Decimal(re.search(r'Chip area for module.*?:\s*([.\d]+)',reports[name])[1])
    abc=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Area =\s*([.\d]+).*Delay =\s*([.\d]+) ps',reports[name])
    assert len(comb)==int(abc[1]) and abs(sum(part.values())-Decimal(abc[2]))<Decimal('.011')
    area_row=dict(design=name,width=width,cells=len(net['cells']),flops=len(ends),
                  area_um2=f'{area:.3f}',flop_um2=f'{len(ends)*areas["DFF_X1"]:.3f}',
                  **{k+'_um2':f'{part[k]:.3f}' for k in ['decode','write','read','shared','live']},
                  clock_fF=f'{len(ends)*ck_cap:.3f}',abc_ps=abc[3],over_cap=len(overloaded),
                  over_slew=len(slow),extrapolated=len(extrap))
    cell_rows=[dict(design=name,cell=t,count=k,area_um2=f'{areas[t]*k:.3f}') for t,k in sorted(mapped.items())]
    return area_row,cell_rows,path_rows


if __name__=='__main__':
    results=[analyze(*args) for args in JOBS]
    emit('area.csv',[a for a,_,_ in results])
    emit('cells.csv',[r for _,rows,_ in results for r in rows])
    emit('paths.csv',[r for _,_,rows in results for r in rows])
    assert Path('proof.log').read_text().count('SAT proof finished - no model found: SUCCESS!')==8
    checks=[s for s in Path('compare.log').read_text().splitlines() if s.startswith('PASS')]
    assert len(checks)==5
    Path('compare.txt').write_text('\n'.join(checks)+'\n')
    for filename in ['map.log','proof.log']:
        Path(filename+'.gz').write_bytes(gzip.compress(Path(filename).read_bytes(),mtime=0))
    files=['cells.lib','cells.lef','RegFileRTL.sv','live.sv','cells.v','map.ys','proof.ys']
    files.extend(n+'.v' for _,_,n in JOBS)
    Path('digests.txt').write_text(''.join(hashlib.sha256(Path(f).read_bytes()).hexdigest()+'  '+f+'\n' for f in files))
