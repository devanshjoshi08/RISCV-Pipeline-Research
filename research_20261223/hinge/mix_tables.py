import csv,sys,collections,statistics as stat
from statistics import median as med,geometric_mean as gm
data=collections.defaultdict(dict)
tags=collections.Counter()
for source in sys.argv[1:]:
    for r in csv.DictReader(open(source)):
        seed,trial,p,n,t,c,v,h,w,*tags1=r.values()
        tags[tuple(int(x)>>12 for x in tags1)]+=1
        data[p,int(n),int(t),c][int(seed),int(trial)]=float(v),float(h),float(w)
m={k:tuple(med(a)for a in zip(*xs.values()))for k,xs in data.items()}
print('clusters',tags.most_common(4))
print('times, ns/item in specialized loops. class hit rate. ratios >1 favor the named variant vs best conventional comparator.')
for pname in ('small','large','slowblock','fastblock','coin','rare','all','mixed'):
    samples=collections.defaultdict(list)
    print(pname,'n plain yield exp wfe blind class blindDSB classDSB sham classHit% server16 server36 class16 class36')
    tests=0
    for p in ('small','large','slowblock','fastblock','coin','rare'):
        if p!=pname and pname not in ('all','mixed'):continue
        if pname=='mixed' and p in ('small','large'):continue
        for n in sorted({k[1]for k in data if k[0]==p}):
            base_order=['plain','yield','exp','wfe','blind','class','blindDSB','classDSB','sham']
            def time(c,t=-1):
                return m[p,n,t if t<=n else -1,c][0]
            base=min(map(time,base_order[:4]))
            times=[time(c)for c in base_order]
            tails=[time(c,t)for c in ('plain','class')for t in (16,36)]
            if pname==p:
                print(p,n,*[round(x,1)for x in times],round(100*m[p,n,-1,'class'][1]),*[round(x,1)for x in tails])
            for name,t in zip([*base_order,'server16','server36','class16','class36'],[*times,*tails]):
                samples[name].append(base/t)
            samples['class/blind gain'].append(time('blind')/time('class'))
            tests+=1
    print(pname,tests,'geomean best traditional / method', {k:round(gm(v),4)for k,v in samples.items()})
    print('wins vs best traditional by >2%',{k:sum(x>1.02 for x in v)for k,v in samples.items()if k not in base_order[:4]})
