"""Compare archived and regenerated simulation tables, including overrides."""
import sys
from records import root,stages
from pathlib import Path
w=Path(sys.argv[1])
n=0
for stage,series in stages.items():
    for key in series.split():
        data=(w/key/'summary.csv').read_bytes()
        if data!=(root/f'e{stage}'/(key+'.csv')).read_bytes():raise ValueError(key)
        n+=data.count(b'\n')-1
print(n,'full-core rows identical')
