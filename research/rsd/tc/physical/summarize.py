"""Validate the archived physical evidence and rebuild all timing/area tables."""
from pathlib import Path
import csv
import gzip
import re
import sys

DESIGNS=('raw_serial','phase_split','phase12')
BASE=Path(sys.argv[1]) if len(sys.argv)>1 else Path('reports')

def read(d,f):
    p=BASE/d/f
    return p.read_text() if p.exists() else gzip.open(str(p)+'.gz','rt').read()

def csvout(f, rows):
    with open(f,'w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def result(d,stage,lib,name,body):
    start=re.search(r'^Startpoint: (\S+)',body,re.M)[1]
    end=re.search(r'^Endpoint: (\S+)',body,re.M)[1]
    slack=float(re.search(r'(-?[0-9.]+)\s+slack \(',body)[1])*1000
    typ=re.search(r'Path Type: (\S+)',body)[1]
    assert (typ=='min')==(name=='hold')
    if stage=='fixed':
        assert 'Corner: '+lib in body and 'ideal' not in body
        if name in ('redirect','feedback','restore'):
            assert dict(redirect='fetch_pc[',feedback='fetch_h[',restore='saved_h[')[name] in body
    return dict(design=d,stage=stage,lib=lib,group=name,start=start,end=end,
                slack_ps=f'{slack:.3f}',period_ps='' if typ=='min' else f'{3200-slack:.3f}')

def audit(d):
    data=read(d,'audit.log')
    assert 'Error:' not in data and '[ERROR' not in data and 'No paths found' not in data
    out=[result(d,'audit','cells',n,b) for n,b in re.findall(r'^PATH (\w+)\n(.*?)(?=^PATH |^END$)',data,re.M|re.S)]
    assert len(out)==12
    return out

def corners(d,coverage,rules):
    data=read(d,'corners.log')
    assert 'Error:' not in data and '[ERROR' not in data and 'No paths found' not in data
    assert 'COVERAGE 272 inputs 32 outputs 4758 registers 1 clocks' in data
    assert 'Found 0 partially unannotated drivers.' in data
    assert 'unconstrained' not in data.lower()
    total,body=re.search(r'Found (\d+) unannotated drivers.\n(.*?)Found 0 partially',data,re.S).groups()
    pins=body.split()
    assert len(set(pins))==len(pins)==int(total)
    others=[x for x in pins if not re.match(r'clkload\d+/Z[N]?$|.+/QN?$',x)]
    assert set(others)=={'update_pc[0]','update_pc[1]','frontend/_6945_/ZN','frontend/_6956_/ZN'},others
    coverage.append(dict(design=d,inputs=272,outputs=32,registers=4758,clocks=1,partial=0,
                         unannotated_drivers=total,unused_dff_outputs=sum(x.endswith(('/Q','/QN')) for x in pins),
                         dummy_outputs=sum(x.startswith('clkload') for x in pins),unused_pc_bits=4))
    out=[]
    pins_by_path={}
    for name,chunk in re.findall(r'^PATH (\w+)\n(.*?)(?=^PATH |^END$)',data,re.M|re.S):
        for lib,body in re.findall(r'^CORNER (\w+)\n(.*?)(?=^CORNER |\Z)',chunk,re.M|re.S):
            out.append(result(d,'fixed',lib,name,body))
            pins_by_path[name,lib]=set(re.findall(r' [v^] (\S+) \(',body))
    assert len(out)==39,(d,len(out))
    for lib,body in re.findall(r'^RULES (\w+)\n(.*?)(?=^RULES |\Z)',data,re.M|re.S):
        slew,_,cap=body.partition('max capacitance')
        failing={line.split()[0] for line in body.splitlines() if '(VIOLATED)' in line}
        rules.append(dict(design=d,lib=lib,slew_violations=slew.count('(VIOLATED)'),
                          capacitance_violations=cap.count('(VIOLATED)'),
                          **{k+'_flagged_pins':len(failing & pins_by_path[k,lib])
                             for k in ['setup','hold','internal','feedback','restore']}))
    return out

def area(d):
    data=read(d,'fix.log')
    p=read(d,'place.log')
    assert 'Error:' not in data and '[ERROR' not in data
    assert 'POST update_en[0] -> update_en[0] local loads 3' in data
    assert data.count('Tie controller/')==(0 if d=='raw_serial' else 6)
    assert re.findall(r'^Total\s+\d+\s+\d+\s+[.\d]+%\s+0 /\s+0 /\s+0$',data,re.M)
    count,um2=re.search(r'^  Total\s+(\d+)\s+([\d.]+)$',data,re.M).groups()
    nets=re.findall(r'Routed nets: (\d+)',data)[-1]
    wire=re.findall(r'Total wirelength: (\d+) um',data)[-1]
    initial=re.search(r'\bPlaceInstsArea:\s+([\d.]+)',p)[1]
    assert 58000 < float(initial) < float(um2)
    a=read(d,'corners.log')
    assert re.search(r'^  Total\s+(\d+)\s+([\d.]+)$',a,re.M).groups()==(count,um2)
    return dict(design=d,mapped_um2=initial,post_cts_um2=um2,cells=count,dffs=4758,
                wires=nets,global_wire_um=wire,overflow=0)

def sensitivity(rows):
    source={(r['design'],r['lib'],r['group']):float(r['period_ps']) for r in rows if r['stage']=='fixed' and r['group']!='hold'}
    out=[]
    for lib in ('cells','fast','slow'):
        for offset in ['internal_only',250,450,650]:
            base=None
            for d in DESIGNS:
                period=source[d,lib,'internal']
                if isinstance(offset,int): period=max(period,source[d,lib,'boundary']+offset-450)
                check=source[d,lib,'setup']
                if offset==450: assert abs(period-check)<0.0011
                if base is None: base=period
                out.append(dict(lib=lib,max_input_ps=offset,design=d,period_ps=f'{period:.3f}',
                                period_change_pct=f'{100*(period/base-1):.3f}',
                                break_even_cycle_reduction_pct=f'{100*(1-base/period):.3f}'))
    return out

if __name__=='__main__':
    groups,coverage,rules,areas=[],[],[],[]
    for d in DESIGNS:
        assert read(d,'pins.tcl')==read(DESIGNS[0],'pins.tcl')
        groups.extend(audit(d))
        groups.extend(corners(d,coverage,rules))
        areas.append(area(d))
    assert len(rules)==9
    csvout('paths.csv',groups)
    csvout('physical.csv',areas)
    csvout('checks.csv',rules)
    csvout('coverage.csv',coverage)
    csvout('sensitivity.csv',sensitivity(groups))
