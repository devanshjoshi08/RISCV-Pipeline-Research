"""Use the same fetcher and decoder except for region selection and expected count."""
from pathlib import Path
import sys,subprocess,os
root=Path(__file__).resolve().parents[1]
w=Path(sys.argv[1]).resolve()
for name in ['fetch','convert']:
    src=(root/'champ'/(name+'.py')).read_text()
    if name=='fetch':
        src=src.replace('names[n]=min(names.get(n,(10**9,\'\')),','names[n]=max(names.get(n,(-1,\'\')),')
        src=src.replace('assert len(names)==20', '''assert len(names)==20
with (Path(__file__).parent/'first.csv').open() as f:
    first={r['program']:r['file'] for r in csv.DictReader(f)}
names={k:v for k,v in names.items() if first[k]!=v[1]}
assert len(names)==18''')
        (w/'first.csv').write_bytes((root/'champ/sources.csv').read_bytes())
        args=[w/'late',w/'spec.json']
        python=sys.executable
    else:
        src=src.replace('==20','==18')
        args=[w/'late',w/'latebranches']
        python=os.getenv('UNICORN_PYTHON',sys.executable)
    f=w/('late-'+name+'.py')
    f.write_text(src)
    subprocess.run([python,'-B',f,*args],check=True)
