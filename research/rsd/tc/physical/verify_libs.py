"""Cross-check the three Liberty views and ORFS typical against the same geometry."""
from pathlib import Path
import re

def library(path):
    text=Path(path+'.lib').read_text()
    cells = {}
    for chunk in re.split('^  cell \\(',text,flags=re.M)[1:]:
        name=chunk.split(')',1)[0]
        area=float(re.search(r'\barea\s*:\s*([\d.]+)',chunk)[1])
        pins=sorted(re.findall(r'^\s*pin\s*\((\w+)\)',chunk,re.M))
        fns=sorted(re.findall(r'^\s*function\s*:\s*(.*);',chunk,re.M))
        cells[name]=(area,pins,fns)
    print(path,len(cells),'cells',sum(len(x[1]) for x in cells.values()),'pins',
          re.findall(r'nom_(?:voltage|temperature)\s*:\s*([\d.]+)',text))
    return cells

typ=library('typical')
assert len(typ)==134
for key in ['fast','slow']:
    view=library(key)
    assert view==typ, set(view)^set(typ)
orfs=library('cells')
assert orfs.keys()-typ.keys()=={'TAPCELL_X1'}
assert all(orfs[k]==v for k,v in typ.items())
text=Path('cells.lib').read_text()
base=Path('typical.lib').read_text()
# ORFS adds one physical-only cell between two filler cells.
assert text.split('  cell (FILLCELL_X1)')[0]==base.split('  cell (FILLCELL_X1)')[0]
assert text.split('  cell (FILLCELL_X2)')[1]==base.split('  cell (FILLCELL_X2)')[1]
lef=Path('mod.lef').read_text()
area={name:float(w)*float(h) for name,w,h in re.findall(
        r'^MACRO (\w+).*?\n\s*SIZE ([\d.]+) BY ([\d.]+) ;',lef,re.S|re.M)}
assert set(area)==set(orfs)
mismatch={k for k,v in orfs.items() if abs(area[k]-v[0])>=1e-6}
assert mismatch=={'FILLCELL_X2'}
print('Unused FILLCELL_X2 Liberty',orfs['FILLCELL_X2'][0],'LEF',area['FILLCELL_X2'])
print('PASS cell names, signal pins, output functions and common LEF areas except unused FILLCELL_X2')
