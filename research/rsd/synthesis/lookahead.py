"""Map fixed serial and lookahead versions and formally compare the full cone."""
from pathlib import Path
from collections import Counter
import csv
import json
import re
import os
import sys
import shutil
import subprocess as sp

sys.dont_write_bytecode = True
from run import HERE, LIBRARY, DIGEST, run, digest, depth
from audit import SOURCE, EXPECTED

CASES = [('raw10',10,5,0),('modulo4',10,5,1),('raw30',30,22,0),
         ('phase22',30,22,2),('phase5',10,5,2),('phase6',10,6,2),
         ('collapse22',30,22,3)]


def build(work):
    work.mkdir(exist_ok=True)
    os.chdir(work)
    sources = [HERE/'ahead.sv',HERE/'miter.sv',HERE/'phase.svh',HERE.parent/'e22/advance.svh']
    for file in sources:
        shutil.copyfile(file,file.name)
    for file,url,sha in [('cells.lib',LIBRARY,DIGEST),('cells.lef',SOURCE,EXPECTED)]:
        if not Path(file).exists():
            sp.run(['curl','-fLsS','--retry','3',url,'-o',file],check=True)
        assert digest(file)==sha
    area = {name:float(w)*float(h) for name,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([\d.]+) BY ([\d.]+) ;',Path('cells.lef').read_text(),re.S|re.M)}
    Path('constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')
    signatures = {}
    with open('ahead.csv','w',newline='') as file, open('proofs.txt','w') as evidence:
        writer = None
        for source in sources:
            print(source.name,digest(source.name),file=evidence)
        for design,w,k,enc in CASES:
            for early in (0,1):
                name=design+('_early' if early else '_serial')
                params=f'-set W {w} -set K {k} -set P 2 -set ENC {enc} -set EARLY {early}'
                path=Path(name+'.ys')
                path.write_text(f"""read_verilog -sv ahead.sv
chparam {params} ahead
synth -top ahead -noabc
abc -liberty cells.lib -constr constraints
clean
write_json {name}.hier.json
flatten -noscopeinfo
clean
stat -liberty cells.lib
write_json {name}.json
rename ahead netlist
write_verilog -noattr {name}.v
design -reset
read_liberty -ignore_miss_func -ignore_miss_dir cells.lib
read_verilog -sv ahead.sv {name}.v miter.sv
chparam {params} miter
prep -top miter -flatten
sat -verify -prove bad 0
""")
                run(os.environ.get('YOSYS','yowasp-yosys'),'-Q','-s',path,log=name+'.log')
                log=Path(name+'.log').read_text()
                assert 'SAT proof finished - no model found: SUCCESS!' in log
                net=json.loads(Path(name+'.json').read_text())['modules']['ahead']
                count=Counter(c['type'] for c in net['cells'].values())
                total=sum(area[cell]*n for cell,n in count.items())
                stat=float(re.search(r"Chip area for module '\\ahead':\s*([.0-9]+)",log)[1])
                assert abs(total-stat)<1e-5, (name,total,stat)
                hierarchical=json.loads(Path(name+'.hier.json').read_text())['modules']
                abc = {}
                for block in log.split("Extracting gate netlist of module ")[1:]:
                    timing = re.findall(r'ABC: WireLoad.*?Delay =\s*([.0-9]+) ps',block)
                    if timing:
                        module = next(t for t in ('select5','candidates','ahead') if t in block.splitlines()[0])
                        assert module not in abc and len(timing)==1
                        abc[module] = timing[0]
                print('\n'+name, 'SAT verified', 'netlist',digest(name+'.v'),file=evidence)
                for line in log.splitlines():
                    if line.startswith(('ABC: WireLoad','ABC: Start-point')):
                        print(line.rstrip(),file=evidence)
                selector_cells=''
                if early:
                    selector, = [m for module,m in hierarchical.items() if 'select5' in module]
                    selector_cells=len(selector['cells'])
                    # Compare identical cell-level pin connections and types, ignoring Yosys IDs.
                    sig = (selector['ports'],sorted((v['type'],sorted(v['connections'].items()))
                                                    for v in selector['cells'].values()))
                    assert sig==signatures.setdefault(w,sig), ('selector mismatch',name)
                    assert len(abc)==(1 if enc==0 else 2), (name,abc)
                else:
                    assert len(abc)==1
                row=dict(design=design,width=w,early=early,gates=sum(count.values()),levels=depth(net),
                         area_um2=f'{total:.3f}',selector_cells=selector_cells,
                         abc_serial_ps=abc['ahead'] if not early else '',
                         abc_candidates_ps=abc['candidates'] if early and enc!=0 else '',
                         abc_selector_ps=abc['select5'] if early else '',sat='PASS')
                if writer is None:
                    writer=csv.DictWriter(file,fieldnames=row,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
                file.flush()
                evidence.flush()
                print(*row.values(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable checks')
    build(Path(sys.argv[1]).resolve())
