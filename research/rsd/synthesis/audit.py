"""Cross-check every mapped area with the matching standard-cell LEF and record critical endpoints."""
import csv
from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess as sp
import sys

sys.dont_write_bytecode = True
from run import DIGEST, JOBS, REV, SHAPES, digest

SOURCE = (f'https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/{REV}/'
          'flow/platforms/nangate45/lef/NangateOpenCellLibrary.macro.lef')
EXPECTED = '840b01e500826096d1edcc752350834da647fdbf360798f243f8122b52b357c3'


def main(work):
    lef = work/'cells.lef'
    if not lef.exists():
        sp.run(['curl','-fLsS','--retry','3',SOURCE,'-o',lef],check=True)
    assert digest(lef)==EXPECTED and digest(work/'cells.lib')==DIGEST
    areas = {name:Decimal(w)*Decimal(h) for name,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([\d.]+) BY ([\d.]+) ;',lef.read_text(),re.S|re.M)}
    assert areas['NAND2_X1']==Decimal('0.798')
    with (work/'mapping.csv').open() as f:
        mapped = list(csv.DictReader(f))
    assert len(mapped)==len(JOBS)==36
    fields=['shape','mode','load_fF','area_from_lef_um2','start','end','abc_path_cells']
    with (work/'paths.csv').open('w', newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        writer.writeheader()
        for row,(s,m,load) in zip(mapped,JOBS):
            assert row['shape']==SHAPES[s] and int(row['mode'])==m and int(row['load_fF'])==load
            name=f'{SHAPES[s]}_{m}_{load}'
            log=(work/(name+'.log')).read_text()
            result=(work/(name+'.check')).read_text()
            assert 'PASS 16384 vectors' in result
            cells=json.loads((work/(name+'.json')).read_text())['modules']['top']['cells']
            area=sum((areas[node['type']] for node in cells.values()),Decimal(0))
            assert area==Decimal(row['area_um2'])
            assert len(cells)==int(row['gates'])
            start=end=''
            pathcells=0
            if cells:
                segment=re.search(r'ABC: Start-point = [^ ]+ \(([^)]+)\).*?End-point = [^ ]+ \(([^)]+)\)',log)
                start,end=[x.replace('\\','').replace(' ','') for x in segment.groups()]
                pathcells=len(re.findall('^ABC: Path ',log,re.M))-1
                assert 0 < pathcells <= int(row['levels'])
            writer.writerow(dict(shape=SHAPES[s],mode=m,load_fF=load,area_from_lef_um2=f'{area:.3f}',
                                 start=start,end=end,abc_path_cells=pathcells))
    print('PASS 36 library and LEF area comparisons, 36 exhaustive RTL and mapped truth tables')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    main(Path(sys.argv[1]).resolve())
