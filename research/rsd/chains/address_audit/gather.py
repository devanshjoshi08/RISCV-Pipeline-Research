"""Reconstruct joint forecast-state counts from corrected schedule archives."""
import csv, hashlib, pathlib, subprocess, sys, tempfile
d=pathlib.Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions required')
with tempfile.TemporaryDirectory() as tmp:
    exe=pathlib.Path(tmp)/'pieces'
    subprocess.run(['c++','-std=c++17','-Wall','-Wextra','-Werror','-O3',d/'pieces.cc','-o',exe],check=True)
    out=['window,flags,count']
    for cohort in ('pilot2','reserved2'):
        for r in csv.DictReader((d.parent/cohort/'runs.csv').read_text().splitlines()):
            w=r['window']
            print(w,flush=True)
            p=pathlib.Path(sys.argv[1])/cohort/w/'timing.bin'
            assert p.stat().st_size==56*int(r['pieces'])
            with p.open('rb') as stream:
                digest=hashlib.sha256()
                for block in iter(lambda:stream.read(1048576),b''):
                    digest.update(block)
                assert digest.hexdigest()==r['sha256']
                stream.seek(0)
                head,*values=subprocess.check_output([exe],stdin=stream,text=True).splitlines()
            assert head==r['pieces']
            out.extend(f'{w},{s}' for s in values)
    path=d/'states.csv'
    text='\n'.join(out)+'\n'
    if '--emit' in sys.argv:path.write_text(text)
    else:assert text==path.read_text()
