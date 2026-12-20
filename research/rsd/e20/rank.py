from pathlib import Path
import sys,csv,math,collections
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
for input in sys.argv[1:]:
    print(Path(input).name)
    data=rows(input)
    for delay in sorted(set(int(r['delay']) for r in data)):
        table=collections.defaultdict(dict)
        for r in data:
            if int(r['delay'])!=delay:continue
            assert r['program'] not in table[r['model']]
            table[r['model']][r['program']]=int(r['misses'])
        ref=table['tag10']
        print('delay',delay,'base',*ref)
        vals={}
        for key,c in table.items():
            assert ref.keys()==c.keys()
            vals[key]=sum(c.values()),sum(c[x]/ref[x] for x in c)/len(c),sum(c[x]<ref[x] for x in c)
        for m in list(table)[:5]+[v for v in sorted(vals,key=vals.get) if v not in list(table)[:5]][:8]:
            print(m,*vals[m],*table[m].values())
