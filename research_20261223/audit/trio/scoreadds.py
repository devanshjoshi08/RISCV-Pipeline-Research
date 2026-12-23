import csv,sys,statistics as s,collections
rows={}
for seed in [418779,928331,114507]:
    with open(f'a{seed}.csv')as f:
        for z in csv.DictReader(f):
            k=tuple(z[v]for v in ['op','lag','writer','reader','offset','seed','trial'])
            stable=all(z[v+'0']==z[v+'1'] and int(z[v+'0'])>>12==1 for v in 'abc')
            if len(sys.argv)>1 and not stable:continue
            rows[k]=tuple(float(z[v])for v in ['ns','first','coverage'])
sets=collections.defaultdict(list)
for (op,lag,writer,reader,off,seed,trial),a in rows.items():
    if off!='8':continue
    for offset in ['64','128']:
        b=rows.get((op,lag,writer,reader,offset,seed,trial))
        if b is None:continue
        group=(writer,reader,op,'early'if int(lag)<11 else 'late',offset)
        sets[group].append((a[0]-b[0],a[1]-b[1],a[2]-b[2],a[0],b[0],a[1],b[1],a[2],b[2]))
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['writer','reader','op','timing','offset','count','dt','dh','dc','near','far','hnear','hfar','cnear','cfar','lo','hi'])
for k,g in sorted(sets.items()):
    z=list(zip(*g))
    if len(g)>1:q=s.quantiles(z[0],n=4);lo,hi=q[0],q[-1]
    else:lo=hi=z[0][0]
    out.writerow([*k,len(g),*[round(s.median(v),4)for v in z],round(lo,3),round(hi,3)])
