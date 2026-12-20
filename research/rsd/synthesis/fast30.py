"""Map six direct candidate networks and verify each against the serial phase transition."""
import csv
import json
from pathlib import Path
import re
import os
import shutil
import sys
sys.dont_write_bytecode=True
from run import HERE,run,digest,depth
from timing import Library,paths


def main(work):
    os.chdir(work)
    lib=Library(Path('cells.lib'))
    for name in ('early30.sv','direct_miter.sv','split30.sv'):
        shutil.copyfile(HERE/name,name)
    area={name:float(w)*float(h) for name,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([\d.]+) BY ([\d.]+) ;',Path('cells.lef').read_text(),re.S|re.M)}

    def selector(name):
        modules=json.loads(Path(name+'.hier.json').read_text())['modules']
        mux,=[v for key,v in modules.items() if 'select5' in key]
        return mux['ports'],sorted((v['type'],sorted(v['connections'].items())) for v in mux['cells'].values())

    common=selector('raw30_early')
    with open('fast30.csv','w',newline='') as f, open('fast30.txt','w') as e:
        writer=None
        for style in (1,2,3,4,5,6):
            src = 'early30.sv' if style<=3 else 'split30.sv'
            name=f'direct{style}'
            script=Path(name+'.ys')
            script.write_text(f"""read_verilog -sv ahead.sv {src}
chparam -set STYLE {style} direct30
synth -top direct30 -noabc
abc -liberty cells.lib -constr constraints
clean
write_json {name}.hier.json
flatten -noscopeinfo
clean
stat -liberty cells.lib
write_json {name}.json
rename direct30 netlist
write_verilog -noattr {name}.v
design -reset
read_liberty -ignore_miss_func -ignore_miss_dir cells.lib
read_verilog -sv ahead.sv {src} {name}.v direct_miter.sv
chparam -set STYLE {style} direct_miter
prep -top direct_miter -flatten
sat -verify -prove bad 0
""")
            run(os.environ.get('YOSYS','yowasp-yosys'),'-Q','-s',script,log=name+'.log')
            log=Path(name+'.log').read_text()
            assert 'SAT proof finished - no model found: SUCCESS!' in log
            assert selector(name)==common
            net=json.loads(Path(name+'.json').read_text())['modules']['direct30']
            total=sum(area[c['type']] for c in net['cells'].values())
            stat=float(re.search(r"Chip area for module '\\direct30':\s*([.0-9]+)",log)[1])
            assert abs(total-stat)<1e-5
            result=dict(style=style,cells=len(net['cells']),levels=depth(net),area_um2=f'{total:.3f}',
                        **paths(lib,net,10),sat='PASS')
            print(name,digest(name+'.v'),'SAT verified',file=e)
            for line in log.splitlines():
                if line.startswith(('ABC: WireLoad','ABC: Start-point')):
                    print(line.rstrip(),file=e)
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=result,lineterminator='\n')
                writer.writeheader()
            writer.writerow(result)
            f.flush()
            print(*result.values(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable checks')
    main(Path(sys.argv[1]).resolve())
