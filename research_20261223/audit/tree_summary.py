import csv,collections,glob
records=[];collect=collections.defaultdict(list)
for file in sorted(glob.glob('tree_*.binary.csv')+glob.glob('tree_*.beam.csv')):
    with open(file) as f:
        rs=list(csv.DictReader(f));assert len(rs)==80,file
        records.extend(rs)
for r in records:
    key=tuple(r[a] for a in ('dim','nodes','batch','chunk','T'))
    collect[key].append(r)
with open('tree_summary.csv','w') as f:
    header=list(records[0].keys());header.remove('first')
    w=csv.DictWriter(f,fieldnames=header);w.writeheader()
    for k,group in collect.items():
        row={a:(group[0][a] if a in header[:5] else max(float(r[a]) for r in group) if a in ['sharpRatio','maxSDOT','maxCompact'] else sum(int(r[a]) for r in group)) for a in header}
        w.writerow(row)
for d in ['576','896']:
    for layout in ['63','31']:
        for T in ['0','1']:
            g=[r for r in records if r['dim']==d and r['nodes']==layout and r['T']==T and r['batch']=='1' and r['chunk']=='1024']
            print(d,layout,T,' '.join(c+'='+str(sum(int(r[c]) for r in g)) for c in ['fullRows','edges','sdotDiff','scalarDiff','sdotChild','sdotCritical','extra','extraAbs','accepted','single','expanded','compactDiff','compactWinner','ambiguousGlobal','replay']))
for c in ['scalarDiff','sdotChild','sdotCritical','extra','extraAbs','sdotMiss','compactDiff','compactWinner','ambiguousGlobal','replay']:
    print(c,sum(int(x[c]) for x in records))
for c in ['maxSDOT','sharpRatio','maxCompact']:print(c,max(float(x[c]) for x in records))
