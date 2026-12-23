from pathlib import Path
import csv,sys
here=Path(__file__).resolve().parent
def rows(p):
    with p.open()as f:return [{k:(int(v) if k not in ['name','type']else v)for k,v in r.items()}for r in csv.DictReader(f)]
def score(p):
    data=rows(p)
    print(p.name)
    for pf in (0,1):
        for gran in (8,16,32):
            use=[r for r in data if r['pf']==pf and r['gran']==gran]
            tot=lambda k:sum(r[k]for r in use)
            print(pf,gran,*[round(tot(k)*1000/tot('roi'),4) for k in ['miss','m9','reuse','reload','still','clean','disjoint','all','both','beyond9','recentactive','fromlive']])
            if gran==16:
                for r in sorted(use,key=lambda r:r['both'],reverse=True)[:4]:
                    print(r['name'],*[round(r[k]*1000/r['roi'],4) for k in ['miss','m9','all','passive','both','beyond9','recentactive']])
if __name__=='__main__':
    for p in sorted(here.glob('bound_*.csv')):score(p)
