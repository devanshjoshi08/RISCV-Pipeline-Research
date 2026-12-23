from pathlib import Path
import statistics as st,csv
for p in sorted(Path(__file__).resolve().parent.glob('sticky*.csv')):
    with p.open()as f:q=list(csv.DictReader(f))
    print(p.name,q[0]['pattern'])
    for mode in ['sel','rev','inc','set','adc','br','indsel']:
        xs=[int(r['ns'])/int(r['n'])for r in q if r['mode']==mode]
        print(mode,len(xs),sum(x<5 for x in xs),*(round(f(xs),3)for f in [min,st.median,max]))
