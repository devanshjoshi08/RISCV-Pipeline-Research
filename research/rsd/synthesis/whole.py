"""Join mapped E24 table and history controller without changing either netlist."""
import csv
from collections import Counter,defaultdict
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True
from run import digest
from audit import EXPECTED
from shell import TYPES
from timing import Library,table


def setup_table(body):
    x,y,*values=[[float(x) for x in line.split(',')] for line in re.findall(r'"([0-9,.eE+-]+)"',body)]
    assert len(x)==len(y)==len(values)==3

    def setup(slew,clock):
        i,j=int(slew>x[1]),int(clock>y[1])
        a,b=(slew-x[i])/(x[i+1]-x[i]),(clock-y[j])/(y[j+1]-y[j])
        result=((1-a)*((1-b)*values[i][j]+b*values[i][j+1])+
                 a*((1-b)*values[i+1][j]+b*values[i+1][j+1]))
        return result, x[0]<=slew<=x[-1] and y[0]<=clock<=y[-1]
    return setup


class Sequential:
    def __init__(self,lib):
        data=lib.text['DFF_X1']
        d=data.split('pin (D) {')[1].split('pin (CK) {')[0]
        self.dcap=float(re.search(r'\bcapacitance\s*:\s*([.0-9]+)',d)[1])
        self.setup={int(t=='rise'):setup_table(body) for t,body in
                    re.findall(r'(fall|rise)_constraint\(Setup_3_3\) \{([^}]+)',d)}
        q=data.split('pin (Q) {')[1].split('pin (QN) {')[0]
        self.maxcap=float(re.search(r'max_capacitance\s*:\s*([.0-9]+)',q)[1])
        self.cq={name:table(body) for name,body in re.findall(r'(\w+)\(Timing_7_7\) \{([^}]+)',q)}
        qn=data.split('pin (QN) {')[1]
        self.qnmax=float(re.search(r'max_capacitance\s*:\s*([.0-9]+)',qn)[1])
        self.cqn={name:table(body) for name,body in re.findall(r'(\w+)\(Timing_7_7\) \{([^}]+)',qn)}
        assert len(self.setup)==2 and len(self.cq)==len(self.cqn)==4


def load_design(file,module):
    return json.loads(Path(file+'.json').read_text())['modules'][module]


def analyze(controller,common,lib,seq,area,table_name,clock=.010):
    chip=load_design(controller,'shell')
    def bits(mod,key):
        return mod['ports'][key]['bits']
    ports={'T':common,'C':chip}
    aliases={}
    for key in ['clk','rst','fetch_h','directions']:
        tb,cb=bits(common,key),bits(chip,key)
        assert len(tb)==len(cb)
        for a,b in zip(tb,cb):
            aliases['C',b]=('T',a)

    def wire(part,ident):
        if isinstance(ident,str):
            assert ident in ('0','1')
            return ident
        return aliases.get((part,ident),(part,ident))

    footprints={}
    gates={}
    nodes,registers,starts={},{},{}
    inverse,overloaded,outside={},set(),set()
    loads=defaultdict(float)
    ff_outputs={wire('C',v):(name,f'{name}[{i}]') for name in ('history_q','direction_q')
                for i,v in enumerate(bits(chip,name))}
    assert len(ff_outputs)==32
    for bit in ff_outputs:
        loads[bit]+=4.0
    groups={key:g for g,keys in {
        'fetch_pc':['fetch_pc'],'service':['service','taken','update_pc','update_h'],
        'reset':['rst','reset_index'],'btb':['btb_hit','is_cond','update_en'],
        'recovery':['saved_h','valid','miss','repair_cond','exec_taken']}.items() for key in keys}
    for part,mod in ports.items():
        for name,port in mod['ports'].items():
            if name in ('clk','directions','fetch_h') or port['direction']=='output':
                continue
            for i,ident in enumerate(port['bits']):
                starts[wire(part,ident)]=(groups[name],f'{name}[{i}]')
        count=Counter(v['type'] for v in mod['cells'].values())
        assert count['DFF_X1']==(4096 if part=='T' else 32)
        footprints[part]=sum(area[k]*n for k,n in count.items())
        gates[part]=sum(count.values())
        log=Path((table_name if part=='T' else controller)+'.log').read_text()
        abcstat=float(re.search(r'Chip area for module .*?:\s*([.0-9]+)',log)[1])
        assert abs(footprints[part]-abcstat)<1e-5
        for cell in mod['cells'].values():
            name=cell['type']
            con={p:wire(part,v) for p,(v,) in cell['connections'].items()}
            if name=='DFF_X1':
                assert con['CK']==('T',bits(common,'clk')[0])
                q=con['Q']
                inverse[con['QN']]=q
                loads[con['D']]+=seq.dcap
                group,label=('table_q','row'+str(q[1])) if part=='T' else ff_outputs[q]
                assert q not in starts
                registers[q]=(group,label,con['D'])
                starts[q]=(group,label)
            else:
                caps,_,_=lib.cell(name)
                output,=set(con)-caps.keys()
                assert output in ('Z','ZN')
                out=con.pop(output)
                assert out not in nodes
                nodes[out]=(name,con)
                for pin,bit in con.items():
                    loads[bit]+=caps[pin]
    assert len(registers)==4128
    for pin,q in inverse.items():
        if pin in loads:
            group,label=starts[q]
            starts[pin]=(group,label+'_inverted')
    assert not nodes.keys() & starts.keys()
    assert not any(k not in starts and k not in nodes and k not in ('0','1') for k in loads)

    def value(lut,slew,bit):
        if not(lut[0][0]<=slew<=lut[0][-1] and lut[1][0]<=loads[bit]<=lut[1][-1]):
            outside.add(bit)
        return lut[2](slew,loads[bit])

    @lru_cache(None)
    def explore(bit):
        if bit in ('0','1'):
            return {}
        if bit in starts:
            group,source=starts[bit]
            if bit in registers or bit in inverse:
                maxcap,cq=(seq.qnmax,seq.cqn) if bit in inverse else (seq.maxcap,seq.cq)
                if loads[bit]>maxcap:
                    overloaded.add(bit)
                return {(group,i):(value(cq['cell_'+s],clock,bit),value(cq[s+'_transition'],clock,bit),source,0)
                        for i,s in enumerate(('fall','rise'))}
            name='BUF_X1'
            data={'A':{(group,i):(0.,clock,source,0) for i in (0,1)}}
        else:
            name,inputs=nodes[bit]
            data={pin:explore(node) for pin,node in inputs.items()}
        output={}
        _,limit,arcs=lib.cell(name)
        if loads[bit]>limit:
            overloaded.add(bit)
        for pin,edge,out,delay,trans in arcs:
            for (group,polarity),(arrival,slew,source,n) in data[pin].items():
                if polarity!=edge:
                    continue
                new=arrival+value(delay,slew,bit)
                slope=value(trans,slew,bit)
                late,slow,origin,levels=output.get((group,out),(-1e9,0.,'',0))
                output[group,out]=(max(late,new),max(slow,slope),source if new>late else origin,
                                   max(levels,n+int(bit in nodes)))
        return output

    maxima,levels=defaultdict(tuple),defaultdict(int)
    for q,(target,label,d) in registers.items():
        for (source,edge),(arrival,slew,origin,n) in explore(d).items():
            slack,inrange=seq.setup[edge](slew,clock)
            if not inrange:
                outside.add(d)
            key=source,target
            maxima[key]=max(maxima[key],((arrival+slack)*1000.,origin,label))
            levels[key]=max(levels[key],n)
    detail=[]
    for (start,end),(delay,origin,target) in sorted(maxima.items()):
        detail.append(dict(design=controller,source=start,destination=end,ps=f'{delay:.2f}',levels=levels[start,end],
                           launch=origin,capture=target))
    def longest(sources,dest):
        return max(maxima[k][0] for k in maxima if k[0] in sources and k[1]==dest)
    lookup=longest(['direction_q','history_q','table_q','fetch_pc','btb','recovery'],'direction_q')
    updates=longest(['table_q','service'],'table_q')
    feedback=max(longest(['history_q','direction_q'],end) for end in ('direction_q','history_q'))
    row=dict(design=controller,table_cells=gates['T'],control_cells=gates['C'],total_cells=sum(gates.values()),dffs=len(registers),
             control_um2=f'{footprints["C"]:.3f}',total_um2=f'{sum(footprints.values()):.3f}',
             feedback_ps=f'{feedback:.2f}',lookup_ps=f'{lookup:.2f}',training_ps=f'{updates:.2f}',
             worst_active_ps=f'{max(v[0] for k,v in maxima.items() if k[0]!="reset"):.2f}',
             max_levels=max(v for k,v in levels.items() if k[0]!='reset'),
             extrapolated_nets=len(outside),overloaded_nets=len(overloaded))
    print(*row.values(),flush=True)
    if outside or overloaded:
        print('Range flags',[(v,round(loads[v],2),nodes.get(v,(starts.get(v),))[0]) for v in sorted(outside|overloaded)][:20])
    explore.cache_clear()
    return row,detail


def main(work,repaired):
    os.chdir(work)
    lib=Library(Path('cells.lib'))
    seq=Sequential(lib)
    assert digest('cells.lef')==EXPECTED
    area={name:float(w)*float(h) for name,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([\d.]+) BY ([\d.]+) ;',Path('cells.lef').read_text(),re.S|re.M)}
    table_name='table_fixed' if repaired else 'table'
    common=load_design(table_name,'CompactDirection')
    rows,paths=[],[]
    for name in TYPES:
        row,detail=analyze(name,common,lib,seq,area,table_name)
        if repaired:
            assert row['overloaded_nets']==row['extrapolated_nets']==0
        rows.append(row)
        paths.extend(detail)
    for file,results in [('whole.csv',rows),('whole_paths.csv',paths)]:
        if not repaired:
            file=file.replace('.csv','_unrepaired.csv')
        with open(file,'w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=results[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(results)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable checks')
    main(Path(sys.argv[1]).resolve(),'--fixed' in sys.argv)
