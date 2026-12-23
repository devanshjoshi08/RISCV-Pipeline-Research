"""Split each benchmark into all and no observed endpoint migration on fast cluster."""
from pathlib import Path
import csv,sys
for name in sys.argv[1:]:
    out=Path('scratch/hinge/stable')
    out.mkdir(parents=True,exist_ok=True)
    with open(name)as f,(out/Path(name).name).open('w')as g:
        src=csv.DictReader(f)
        dst=csv.DictWriter(g,src.fieldnames);dst.writeheader()
        n=kept=0
        for z in src:
            n+=1
            if z['r0']!=z['r1'] or z['s0']!=z['s1']:continue
            if int(z['r0'])>>12!=1 or int(z['s0'])>>12!=1:continue
            kept+=1;dst.writerow(z)
        print(name,kept,n)
