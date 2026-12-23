from collections import Counter,defaultdict
from statistics import median as med
import sys,csv
data=defaultdict(dict);tag=Counter();stable='--stable' in sys.argv
for f in sys.argv[1:]:
    if f.startswith('--'):continue
    for z in csv.DictReader(open(f)):
        t,q,n,w,c,delay,offset,a,y,b,total,*ids=z.values()
        if int(c)==0:ids=ids[:4]
        r=tuple(int(x)>>12 for x in ids)
        tag[r]+=1
        if stable and (ids[::2]!=ids[1::2]or any(v!=1 for v in r)):continue
        data[int(q),int(n),int(w),int(c),int(offset)%256][f,int(t)]=tuple(map(float,(a,total,b)))
print('clusters',tag.most_common(5),'cells',sum(map(len,data.values())),sum(tag.values()))
ws=sorted(set(x[2]for x in data))
for m in (0,1,2):
 for q in [0,1]:
    for c in [0,56]:
        for n in [64,72,96]:
            print(['first','whole','pub'][m],'stream',q,'secondary',c,'bytes',n,'work, median 0:32:224, paired 64−0,96−32,128−0, 160−32')
            for w in ws:
                def get(x):return data[q,n,w,c,x]
                def paired(x,y,repeat):
                    values=[]
                    for off in ([0,128]if repeat else [0]):
                        a=get(x+off);b=get(y+off)
                        values.extend(a[item][m]-b[item][m]for item in a.keys()&b.keys())
                    return round(med(values),1)if values else '.'
                def mid(x):
                    v=[t[m]for t in get(x).values()]
                    return round(med(v),1)if v else '.'
                print(w,*[mid(x)for x in range(0,256,32)],paired(64,0,1),paired(96,32,1),paired(128,0,0),paired(160,32,0))
