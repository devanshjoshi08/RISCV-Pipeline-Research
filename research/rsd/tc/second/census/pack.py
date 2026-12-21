from pathlib import Path
import sys,csv,lzma
here=Path(__file__).resolve().parent
src,dst=map(Path,sys.argv[1:3])
for g,inputs in [('confirmation','finalapps'),('new9','newapps'),('old45','inputs')]:
    folder=src/g
    assert '0 failures' in (src/(g+'.log')).read_text()
    for r in csv.DictReader((here.parent/inputs/'manifest.csv').open()):
        p=r['program']
        data=(folder/(p+'_literalL.log')).read_bytes()
        assert data.count(b' done=1\n')==data.count(b'OBS cycles=')==1
        with lzma.open(dst/(p+'.xz'),'xb',preset=2) as out:out.write(data)
