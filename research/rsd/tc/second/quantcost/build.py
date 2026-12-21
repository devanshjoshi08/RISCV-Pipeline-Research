"""Map isolated static SoomRV cones under the original serial flow in scratch."""
from pathlib import Path
import csv
from decimal import Decimal
import json
import os
import re
import subprocess as sp
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
ENC = HERE.parent/'encoding'
SYN = HERE.parents[2]/'synthesis'
sys.path.insert(0,str(SYN))
from run import LIBRARY,DIGEST,digest
from audit import SOURCE,EXPECTED

JOBS = ['raw','long','joint','projection','literal','quantized']


def write_csv(name,rows):
    with Path(name).open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def run_ys(name,commands):
    Path(name+'.ys').write_text('\n'.join(commands)+'\n')
    with Path(name+'.log').open('w') as f:
        sp.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s',name+'.ys'],check=True,
               stdout=f,stderr=sp.STDOUT)
    return Path(name+'.log').read_text()


def extract(soom):
    sp.run([sys.executable,'-B',ENC/'extract.py',soom],check=True)
    src=Path('cone.sv').read_text()
    assert digest(Path('cone.sv'))=='b7e0c9668a295b0ffc2acf26b86a56cdbe96187792f306681cafe55ee538c1a4'
    start=src.index('BHist_t recHistory;')
    block=src.index('        assign tc_pred_view[tc_i] = tc_short_enabled')
    end=src.index('    end else begin : tc_unmodified',block)
    for name in JOBS[-2:]:
        replacement=''.join(f'        assign tc_{key}_view[tc_i] = '
            f'{{{v}[63:32],tc_{name}({v})}};\n' for key,v in
            [('pred','IN_predHistory'),('write','IN_writeHistory')])
        s=src[:start]+(HERE/'views.svh').read_text()+src[start:block]+replacement+src[end:]
        # Use MODE=0 for the entire original controller and write/recovery logic.
        assert s.count('tc_step64(')==6 and s.count('tc_'+name+'(')==3
        assert src[start:block] in s and s.endswith(src[end:])
        Path(name+'.sv').write_text(s)


def setup():
    for file,url,key in [('cells.lib',LIBRARY,DIGEST),('cells.lef',SOURCE,EXPECTED)]:
        if not Path(file).is_file():
            sp.run(['curl','-fsSL','--retry','3',url,'-o',file],check=True)
        assert digest(Path(file))==key
    Path('constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')


def source(name):
    i=JOBS.index(name)
    return f'read_verilog -sv {"cone" if i<4 else name}.sv\nchparam -set MODE {i if i<4 else 0} cone'


def map_all():
    items=['read_liberty -ignore_miss_func -ignore_miss_dir cells.lib',
           'write_verilog -noattr cells.v','design -reset']
    for name in JOBS:
        items.append(f'''log ==== {name} ====
{source(name)}
synth -top cone -noabc
abc -liberty cells.lib -constr constraints
clean
read_liberty -lib -ignore_miss_func -ignore_miss_dir cells.lib
check -assert
stat -liberty cells.lib
rename cone mapped_{name}
write_json {name}.json
write_verilog -noattr {name}.v
design -reset''')
    log=run_ys('map',items)
    areas={n:Decimal(w)*Decimal(h) for n,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([.\d]+) BY ([.\d]+) ;',Path('cells.lef').read_text(),re.M|re.S)}
    data=re.split(r'^==== (\w+) ====$',log,flags=re.M)
    assert data[1::2]==JOBS
    rows=[]
    for name,part in zip(JOBS,data[2::2]):
        cells=json.loads(Path(name+'.json').read_text())['modules']['mapped_'+name]['cells']
        assert all('FF' not in c['type'] and 'LAT' not in c['type'] for c in cells.values())
        assert all(isinstance(b,int) for c in cells.values() for bits in c['connections'].values() for b in bits)
        area=sum(areas[c['type']] for c in cells.values())
        assert area==Decimal(re.search(r'Chip area for module.*?:\s*([.\d]+)',part)[1])
        abc=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Area =\s*([.\d]+).*Delay =\s*([.\d]+) ps',part)
        assert len(cells)==int(abc[1]) and abs(area-Decimal(abc[2]))<Decimal('.011')
        endpoints=re.search(r'ABC: Start-point = [^ ]+ \(([^)]+)\).*?End-point = [^ ]+ \(([^)]+)\)',part)
        start,end=[p.replace(chr(92),'').replace(' ','') for p in endpoints.groups()]
        rows.append(dict(design=name,gates=len(cells),area_um2=f'{area:.3f}',delay_ps=abc[3],start=start,end=end))
    write_csv('cost.csv',rows)
    with (ENC/'cost.csv').open() as f:
        assert list(csv.DictReader(f))[:4]==list(csv.DictReader(Path('cost.csv').read_text().splitlines()))[:4]
    # Run the identical timing function with just the static job list and module path adapted.
    timing=(ENC/'paths.py').read_text()
    cut=timing.index('rows=sum((paths(d)')
    code=timing[:cut].replace("Path(__file__).resolve().parents[3]/'synthesis'",repr(str(SYN)))
    code+=f'rows=sum((paths(d) for d in {JOBS!r}),[])\n'+timing[timing.index("with Path('paths.csv')",cut):]
    Path('timing_jobs.py').write_text(code)
    sp.run([sys.executable,'-B','timing_jobs.py'],check=True)
    print(Path('cost.csv').read_text(),end='')


if __name__=='__main__':
    setup()
    extract(Path(sys.argv[1]).resolve())
    map_all()
