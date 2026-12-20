"""Transparent combinational path estimate on the flattened, mapped ahead designs.

Uses the Nangate45 nonlinear delay tables, nominal capacitance, zero wire
capacitance and a 10 ps transition entering the external BUF_X1 on each input.
All conditional arcs compete. Arrival and output slew maxima propagate
independently per polarity and source group. This deliberately permits
pessimism and is not a replacement for physical static timing analysis.
"""
import bisect
from collections import defaultdict
import csv
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from run import DIGEST, digest


def table(text):
    def numbers(s):
        return [float(x) for x in s.split(',')]
    x,y,*lines = re.findall(r'"([0-9,.eE+-]+)"', text)
    x,y=map(numbers,(x,y))
    values=list(map(numbers,lines))
    assert len(x)==len(y)==len(values)==7 and all(len(line)==7 for line in values)
    assert all(x[i]<x[i+1] and y[i]<y[i+1] for i in range(6))

    def bracket(axis,v):
        pos=bisect.bisect_right(axis,v)-1
        pos=min(5,max(0,pos))
        return pos,(v-axis[pos])/(axis[pos+1]-axis[pos])

    def get(slew,load):
        i,a=bracket(x,slew)
        j,b=bracket(y,load)
        return ((1-a)*((1-b)*values[i][j]+b*values[i][j+1]) +
                a*((1-b)*values[i+1][j]+b*values[i+1][j+1]))

    # Confirm interpolation reproduces every table knot.
    for i in range(7):
        for j in range(7):
            assert abs(get(x[i],y[j])-values[i][j])<1e-12
    return x,y,get


class Library:
    def __init__(self,lib):
        assert digest(lib)==DIGEST
        chunks=re.split(r'^  cell \((\w+)\) \{',lib.read_text(),flags=re.M)
        self.text=dict(zip(chunks[1::2],chunks[2::2]))

    @lru_cache(None)
    def cell(self,name):
        pins=re.split(r'^\tpin \((\w+)\) \{',self.text[name],flags=re.M)
        caps,arcs={},[]
        for pin,body in zip(pins[1::2],pins[2::2]):
            if re.search(r'direction\s*:\s*input',body):
                caps[pin]=float(re.search(r'\bcapacitance\s*:\s*([.0-9]+)',body)[1])
                continue
            assert pin in ('Z','ZN'), (name,pin)
            capmax=float(re.search(r'max_capacitance\s*:\s*([.0-9]+)',body)[1])
            for arc in re.findall(r'\n\t\ttiming \(\) \{(.*?)\n\t\t\}',body,re.S):
                source=re.search(r'related_pin\s*:\s*"(\w+)"',arc)[1]
                sense=re.search(r'timing_sense\s*:\s*(\w+)',arc)[1]
                assert sense in ('positive_unate','negative_unate','non_unate')
                data={t:table(txt) for t,txt in re.findall(r'(\w+)\(Timing_7_7\) \{([^}]+)',arc)}
                for rise,polarity in enumerate(('fall','rise')):
                    delay=data['cell_'+polarity]
                    trans=data[polarity+'_transition']
                    assert delay[:2]==trans[:2]
                    directions=(0,1) if sense=='non_unate' else (rise ^ (sense=='negative_unate'),)
                    for incoming in directions:
                        arcs.append((source,incoming,rise,delay,trans))
        assert set(caps)=={arc[0] for arc in arcs} and arcs, name
        return caps,capmax,arcs


def paths(lib,net,driver_slew_ps):
    cell_inputs,starts,load={}, {}, defaultdict(float)
    for name,port in net['ports'].items():
        for i,bit in enumerate(port['bits']):
            if port['direction']=='input':
                starts[bit]=('h',f'h[{i}]') if name=='h' else ('late',name)
            else:
                load[bit]+=4.0
    for cell in net['cells'].values():
        name=cell['type']
        caps,_,_=lib.cell(name)
        inputs={}
        outputs=[]
        for pin,(bit,) in cell['connections'].items():
            if pin in caps:
                inputs[pin]=bit
                load[bit]+=caps[pin]
            else:
                outputs.append(bit)
        out,=outputs
        assert out not in starts and out not in cell_inputs and inputs.keys()==caps.keys()
        cell_inputs[out]=(name,inputs)

    outside,over=set(),set()
    @lru_cache(None)
    def explore(bit):
        if bit in ('0','1'):
            return {}
        if bit in starts:
            group,source=starts[bit]
            name='BUF_X1'
            data={'A':{(group,sign):(0.,driver_slew_ps/1000.,source) for sign in (0,1)}}
        else:
            name,incoming=cell_inputs[bit]
            data={pin:explore(node) for pin,node in incoming.items()}
        outputs={}
        _,limit,arcs=lib.cell(name)
        if load[bit]>limit:
            over.add(bit)
        for pin,edge,out,delay,transition in arcs:
            for (group,polarity),(arrival,slew,source) in data[pin].items():
                if polarity!=edge:
                    continue
                if not (delay[0][0]<=slew<=delay[0][-1] and delay[1][0]<=load[bit]<=delay[1][-1]):
                    outside.add(bit)
                new_arrival=arrival+delay[2](slew,load[bit])
                new_slew=transition[2](slew,load[bit])
                old,old_slew,old_source=outputs.get((group,out),(-1e9,0.,''))
                outputs[group,out]=(max(old,new_arrival),max(new_slew,old_slew),
                                    source if new_arrival>old else old_source)
        return outputs

    arrivals=defaultdict(list)
    for idx,bit in enumerate(net['ports']['q']['bits']):
        for (group,_),(a,s,src) in explore(bit).items():
            arrivals[group].append((a*1000.,src,f'q[{idx}]'))
    history,hstart,hend=max(arrivals['h'])
    late,lstart,lend=max(arrivals['late'])
    return dict(history_ps=f'{history:.2f}',controls_ps=f'{late:.2f}',whole_ps=f'{max(late,history):.2f}',
                lead_to_hide_history_ps=f'{max(0,history-late):.2f}',history_path=hstart+'->'+hend,
                control_path=lstart+'->'+lend,extrapolated_nets=len(outside),overloaded_nets=len(over))


def main(work):
    lib=Library(work/'cells.lib')
    with (work/'ahead.csv').open() as f:
        records=list(csv.DictReader(f))
    assert len(records)==14
    with (work/'timing.csv').open('w',newline='') as f:
        writer=None
        for slew in (10,5,30):
            checks={}
            for row in records:
                design=row['design']+('_early' if row['early']=='1' else '_serial')
                net=json.loads((work/(design+'.json')).read_text())['modules']['ahead']
                result=dict(design=design,input_slew_ps=slew,**paths(lib,net,slew))
                if row['early']=='1':
                    assert result['controls_ps']==checks.setdefault(row['width'],result['controls_ps'])
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=result,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(result)
                if slew==10:
                    print(*result.values())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable checks')
    main(Path(sys.argv[1]).resolve())
