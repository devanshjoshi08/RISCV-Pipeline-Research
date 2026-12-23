from pathlib import Path
import csv,math
def read(path):
    with path.open()as f:return list(csv.DictReader(f))
for path in sorted(Path(__file__).resolve().parent.glob('planes_*.csv')):
    rows=read(path)
    print(path.stem)
    for key in sorted({tuple(int(r[k])for k in ['group','bits','shift'])for r in rows}):
        g,b,s=key
        use=[r for r in rows if tuple(int(r[k])for k in ['group','bits','shift'])==key]
        a={k:sum(float(r[k])for r in use)for k in rows[0]}
        print(*key,*(round(100*a[k]/a['count'],3)for k in ['zeros','simple','cert_s','cert_r','cert_nonzero','same4','same8','scaled_exact']),round(100*a['cert_r']/a['count']*s/8,3),round(a['incumbent']/a['groups'],2))
