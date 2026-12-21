"""Map each static build and retain ABC path traces. Execute in scratch."""
import sys,os,subprocess
from pathlib import Path
from decimal import Decimal
from collections import Counter
import json,re,gzip,csv
syn=Path(__file__).resolve().parents[3]/'synthesis'
sys.path.insert(0,str(syn))
from run import LIBRARY,DIGEST,digest
from audit import SOURCE,EXPECTED
for file,url,key in [('cells.lib',LIBRARY,DIGEST),('cells.lef',SOURCE,EXPECTED)]:
    if not Path(file).is_file():
        subprocess.run(['curl','-fsSL','--retry','3',url,'-o',file],check=True)
    assert digest(file)==key
Path('constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')
areas={n:Decimal(w)*Decimal(h) for n,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([.\d]+) BY ([.\d]+) ;',Path('cells.lef').read_text(),re.M|re.S)}
script=['read_liberty -ignore_miss_func -ignore_miss_dir cells.lib','write_verilog -noattr cells.v','design -reset']
jobs=['raw','long','joint','projection','append','project','stride','code','shuffled']
if sys.argv[1:]==['--parallel']: jobs=jobs[:3]
if sys.argv[1:]==['--redundant']: jobs=['extra']
for i,name in enumerate(jobs,2 if jobs==['extra'] else 0):
    mod='cone' if i<4 else name if i<6 else 'fold_'+name
    script.append('log ==== '+name+' ====')
    script.append('read_verilog -sv '+('cone.sv' if i<4 else 'blocks.sv' if i<6 else mod+'.sv'))
    if i<4: script.append(f'chparam -set MODE {i} cone')
    script.append(f'''synth -top {mod} -noabc
abc -liberty cells.lib -constr constraints
clean
read_liberty -lib -ignore_miss_func -ignore_miss_dir cells.lib
check -assert
stat -liberty cells.lib
rename {mod} mapped_{name}
write_json {name}.json
write_verilog -noattr {name}.v
design -reset''')
Path('map.ys').write_text('\n'.join(script)+'\n')
with Path('map.log').open('w') as f:
    subprocess.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s','map.ys'],check=True,stdout=f,stderr=subprocess.STDOUT)
log=Path('map.log').read_text()
data=re.split(r'^==== (\w+) ====$',log,flags=re.M)
assert data[1::2]==jobs
rows=[]
for name,part in zip(jobs,data[2::2]):
    cells=json.loads(Path(name+'.json').read_text())['modules']['mapped_'+name]['cells']
    counts=Counter(c['type'] for c in cells.values())
    area=sum(areas[t]*n for t,n in counts.items())
    assert area==Decimal(re.search(r'Chip area for module.*?:\s*([.\d]+)',part)[1])
    abc=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Area =\s*([.\d]+).*Delay =\s*([.\d]+) ps',part)
    assert len(cells)==int(abc[1]) and abs(area-Decimal(abc[2]))<Decimal('.011')
    endpoints=re.search(r'ABC: Start-point = [^ ]+ \(([^)]+)\).*?End-point = [^ ]+ \(([^)]+)\)',part)
    start,end=[x.replace('\\','').replace(' ','') for x in endpoints.groups()]
    rows.append(dict(design=name,gates=len(cells),area_um2=f'{area:.3f}',delay_ps=abc[3],start=start,end=end))
with Path('cost.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
Path('map.log.gz').write_bytes(gzip.compress(log.encode(),mtime=0))
