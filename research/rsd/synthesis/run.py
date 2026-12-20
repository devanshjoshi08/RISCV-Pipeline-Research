"""Map and exhaustively compare the E22 combinational feedback block."""
import csv
from collections import Counter
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys

HERE = Path(__file__).resolve().parent
REV = 'bf9f1d2b54e0a34cd87dc9c09b47aa2719a8d15b'
LIBRARY = (f'https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/{REV}/'
           'flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib')
DIGEST = '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1'
LABELS = ['raw','saturate4','reconstruct4','collapse4','fixed4','modulo4','saturate5','fixedRLE']
SHAPES = ['direct','enabled1','enabled2','fetch2']
JOBS = [(s,m,4) for s in range(4) for m in range(8)]
JOBS += [(3,m,load) for load in (1,16) for m in (0,5)]


def run(*cmd, log):
    with open(log,'w') as f:
        sp.run(cmd,check=True,stdout=f,stderr=sp.STDOUT)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def depth(design):
    # One combinational output per mapped cell, no internal sequential nodes.
    sources = {bit for p in design['ports'].values() if p['direction']=='input' for bit in p['bits']}
    inputs = {}
    for cell in design['cells'].values():
        con = cell['connections']
        outputs = set(con) & {'Z','ZN'}
        assert len(outputs)==1 and all(len(p)==1 for p in con.values()), cell
        out = con[outputs.pop()][0]
        assert out not in inputs and out not in sources
        inputs[out] = [p[0] for k,p in con.items() if k not in ('Z','ZN')]

    @lru_cache(None)
    def level(bit):
        if bit in sources or bit in ('0','1'):
            return 0
        return 1 + max(level(b) for b in inputs[bit])
    result = max(level(b) for b in design['ports']['q']['bits'])
    assert all(level(b) <= result for b in inputs)
    return result


def measure(shape,mode,load,area):
    label = f'{SHAPES[shape]}_{mode}_{load}'
    script = Path(label+'.ys')
    Path('constraints').write_text(f'set_driving_cell BUF_X1\nset_load {load}.0\n')
    script.write_text(f"""read_verilog -sv top.sv
chparam -set MODE {mode} -set SHAPE {shape} top
synth -top top -noabc
abc -liberty cells.lib -constr constraints
clean
stat -liberty cells.lib
write_json {label}.json
rename top netlist
write_verilog -noattr {label}.v
""")
    run(os.environ.get('YOSYS','yowasp-yosys'),'-Q','-s',script,log=label+'.log')
    log = Path(label+'.log').read_text()
    net = json.loads(Path(label+'.json').read_text())
    design = net['modules']['top']
    assert set(net['modules'])=={'top'}
    p = design['parameter_default_values']
    assert int(p['MODE'],2)==mode and int(p['SHAPE'],2)==shape
    counts = Counter(cell['type'] for cell in design['cells'].values())
    gates = sum(counts.values())
    total = sum(area[cell]*n for cell,n in counts.items())
    stages = depth(design)
    if gates:
        assert 'Setting driving cell to be "BUF_X1"' in log
        assert f'Setting output load to be {load}.000000' in log
        summary = [x for x in log.splitlines() if x.startswith('ABC: WireLoad')]
        assert len(summary)==1 and 'WireLoad = "none"' in summary[0]
        timing = re.search(r'Gates =\s*(\d+).*?Area =\s*([.0-9]+).*?Delay =\s*([.0-9]+) ps',summary[0])
        assert int(timing[1])==gates and abs(total-float(timing[2]))<0.011
        stat = float(re.search(r"Chip area for module.*?:\s*([.0-9]+)",log)[1])
        assert abs(total-stat)<1e-5
        delay = timing[3]
    else:
        assert shape==mode==0 and stages==0
        delay = ''
        summary = ['Raw shift is wiring. No ABC timing arc.']

    # Trial vectors cover all 1,024 words and every assignment of two
    # outcomes and two enables, including unused inputs on smaller blocks.
    run('./oracle',str(mode),str(shape),log='oracle.hex')
    assert len(Path('oracle.hex').read_text().splitlines())==16384
    run('iverilog','-g2012','-s','tb',f'-Ptb.MODE={mode}',f'-Ptb.SHAPE={shape}',
        '-o','check','tb.sv','top.sv',label+'.v','cells.v',log=label+'.compile')
    run('vvp','check',log=label+'.check')
    assert 'PASS 16384 vectors' in Path(label+'.check').read_text()
    record = dict(shape=SHAPES[shape],mode=mode,encoding=LABELS[mode],load_fF=load,
                  gates=gates,levels=stages,area_um2=f'{total:.3f}',
                  nand2_area_equiv=f'{total/area["NAND2_X1"]:.2f}',abc_delay_ps=delay,
                  rtl_and_mapped_vectors=16384)
    evidence = [label, summary[0].rstrip(),
                ' '.join(f'{cell}={n}' for cell,n in sorted(counts.items())) or '(no cells)',
                f'Netlist SHA-256 {digest(label+".v")}', 'PASS 16384 vectors']
    return record, evidence


def main(work):
    work.mkdir(exist_ok=True)
    os.chdir(work)
    if not Path('cells.lib').exists():
        sp.run(['curl','-fLsS','--retry','3',LIBRARY,'-o','cells.lib'],check=True)
    assert digest('cells.lib')==DIGEST
    area = {name:float(um) for name, um in re.findall(
        r'^\s*cell\s*\((\w+)\)\s*\{.*?\barea\s*:\s*([.0-9]+);',
        Path('cells.lib').read_text(),re.S|re.M)}
    assert area['NAND2_X1']==0.798
    files = [HERE/'top.sv', HERE/'tb.sv', HERE/'oracle.cpp', HERE.parent/'e21/history.hpp',
             HERE.parent/'e22/advance.svh']
    for source in files:
        shutil.copyfile(source,source.name)
    run(os.environ.get('CXX','c++'),'-std=c++17','-Wall','-Wextra','-Werror','-O2',
        'oracle.cpp','-o','oracle',log='compile.log')
    run(os.environ.get('YOSYS','yowasp-yosys'),'-Q','-p',
        'read_liberty -ignore_miss_func -ignore_miss_dir cells.lib; write_verilog -noattr cells.v',
        log='cells.log')
    with Path('mapping.csv').open('w',newline='') as output, Path('evidence.txt').open('w') as evidence:
        print('Input digests',file=evidence)
        for path in files+[Path('cells.lib')]:
            print(path.name,digest(path.name),file=evidence)
        writer = None
        for job in JOBS:
            row, detail = measure(*job,area)
            print(*row.values(),flush=True)
            print('',*detail,sep='\n',file=evidence,flush=True)
            if writer is None:
                writer = csv.DictWriter(output,fieldnames=list(row),lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
            output.flush()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    main(Path(sys.argv[1]).resolve())
