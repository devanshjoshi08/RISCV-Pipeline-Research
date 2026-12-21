"""Immediate training only. Ordinal here is the conditional sequence number."""
import sys,re,struct,tarfile,csv,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1]
with (here/'unseen/audit.csv').open() as f:ref={r['program']:r for r in csv.DictReader(f)}
with tarfile.open(here/'run/rtlnew.tar.xz','r|xz') as t:
    for file in t:
        if file.name.endswith('_ct30/sim.log'):
            p=file.name.split('/')[0][:-5]
            h=hashlib.sha256()
            pos=0
            with (Path(sys.argv[1])/(p+'.br')).open('wb') as out:
                for a,b in re.findall(rb'^SITE (\d+) \d+ [01] ([01])$',t.extractfile(file).read(),re.M):
                    h.update(a+b' '+b+b'\n');pos+=1
                    out.write(struct.pack('<IIB',int(a),pos,int(b)))
            r=ref.pop(p)
            assert h.hexdigest()==r['pc_outcome_sha256'] and pos==int(r['conditional'])
assert not ref
