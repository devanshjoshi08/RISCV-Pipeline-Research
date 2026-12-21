"""Specialize the E28 validated x86 downloader and decoder for all other regions."""
from pathlib import Path
import sys,subprocess,os,csv
root=Path(__file__).resolve().parents[2]
w=Path(sys.argv[1]).resolve()
w.mkdir(exist_ok=True)
meta=Path(sys.argv[2]).resolve()
for name in ['fetch','convert']:
    src=(root/'champ'/(name+'.py')).read_text()
    if name=='fetch':
        keys=[]
        for file in ['champ/sources.csv','e28/sources.csv']:
            with (root/file).open() as f:keys.extend(row['file'] for row in csv.DictReader(f))
        assert len(set(keys))==38
        src=src.replace('names={}',f'previous={sorted(keys)!r}\nnames={{}}')
        src=src[:src.index('    n=matched')] + '''    if row['key'] not in previous:
        names[matched[1]+'-'+matched[2]+'B']=(int(matched[2]),row['key'])
assert len(names)==57
''' + src[src.index('def fetch(item):'):]
        args=[w/'data',meta]
        python=sys.executable
    else:
        src=src.replace('==20','==57')
        args=[w/'data',w/'branches']
        python=os.getenv('UNICORN_PYTHON',sys.executable)
    f=w/(name+'.py')
    f.write_text(src)
    subprocess.run([python,'-B',f,*args],check=True)
