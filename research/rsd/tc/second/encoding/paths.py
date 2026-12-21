"""Group paths on the mapped combinational circuits by input and destination.
Use the same pinned slew/load conventions as the earlier Nangate45 maps.
"""
from collections import defaultdict
from functools import lru_cache
import csv,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'synthesis'))
from timing import Library
lib=Library(Path('cells.lib'))

def paths(design):
    net=json.loads(Path(design+'.json').read_text())['modules']['mapped_'+design]
    cap=defaultdict(float)
    source,graph,dest=[],{},[]
    inputs={}
    for name,p in net['ports'].items():
        for i,b in enumerate(p['bits']):
            pin=f'{name}[{i}]'
            if p['direction']=='input':
                g=name
                if name=='ctl':
                    g=('predicted_bit' if i==7 else 'earlier_bit' if i==2 else
                       'fetch_enable' if 4<=i<=6 else 'recovery_select' if i==0 else 'packet_controls')
                inputs[b]=(g,pin)
            else:
                cap[b]+=4.0
                g=name if name=='updated' else name+'_'+str(4<<(i//17))
                dest.append((g,pin,b))
    for cell in net['cells'].values():
        typ=cell['type']
        con={pin:bits[0] for pin,bits in cell['connections'].items()}
        incaps=lib.cell(typ)[0]
        out,=set(con)-set(incaps)
        for pin,c in incaps.items(): cap[con[pin]]+=c
        assert con[out] not in graph
        graph[con[out]]=(typ,con)
    over,extrap=set(),set()
    @lru_cache(None)
    def visit(b):
        if b in ('0','1'): return {}
        if b in inputs:
            g,start=inputs[b]
            typ='BUF_X1'
            states={'A':{(g,i):(0.0,0.010,start,0) for i in (0,1)}}
        else:
            typ,con=graph[b]
            states={p:visit(con[p]) for p in lib.cell(typ)[0]}
        result={}
        _,maxcap,arcs=lib.cell(typ)
        if cap[b]>maxcap: over.add(b)
        for pin,pinpol,outpol,delay,slew in arcs:
            for (g,pol),(a,s,start,depth) in states[pin].items():
                if pol!=pinpol: continue
                if not (delay[0][0]<=s<=delay[0][-1] and delay[1][0]<=cap[b]<=delay[1][-1]):
                    extrap.add(b)
                arrival=a+delay[2](s,cap[b])
                out_slew=slew[2](s,cap[b])
                old,transition,first,count=result.get((g,outpol),(-1,0,'',0))
                result[g,outpol]=(max(arrival,old),max(out_slew,transition),
                                  start if arrival>old else first,depth+1 if arrival>old else count)
        return result
    worst=defaultdict(list)
    for g,pin,b in dest:
        for (src,_),(arrival,_,start,n) in visit(b).items():
            worst[src,g].append((arrival*1000,start,pin,n-1))
    out=[]
    for (src,g),all_paths in sorted(worst.items()):
        t,start,pin,n=max(all_paths)
        out.append(dict(design=design,source=src,target=g,ps=f'{t:.2f}',start=start,end=pin,
                        cells=n,design_overloaded=len(over),design_extrapolated=len(extrap)))
    return out

rows=sum((paths(d) for d in (('extra',) if sys.argv[1:]==['--redundant'] else ('raw','long','joint') if sys.argv[1:]==['--parallel'] else ('raw','long','joint','projection','append','project','stride','code','shuffled'))),[])
with Path('paths.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
