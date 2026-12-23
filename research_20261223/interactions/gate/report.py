from pathlib import Path
import csv,math,sys
here=Path(__file__).resolve().parent
def groups(path):
    with path.open()as f:rows=list(csv.DictReader(f))
    for g in sorted({int(r['group']) for r in rows}):
        for b in sorted({int(r['bits']) for r in rows}):
            use=[r for r in rows if int(r['group'])==g and int(r['bits'])==b]
            yield g,b,{key:sum(float(r[key]) for r in use) for key in use[0]}
def main():
    for path in sys.argv[1:]:
        print(path)
        for g,b,r in groups(Path(path)):
            print(g,b,*(round(100*r[k]/r['count'],3)for k in ['zeros','cauchy_all','cauchy_first','cauchy_gate','cauchy_top1','cauchy_top4','cauchy_first16','cauchy_live']),round(r['incmax']/r['groups'],2),round(math.sqrt(r['err2']/r['x2']),3))
if __name__=='__main__':main()
