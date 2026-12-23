from collections import Counter,defaultdict
import sys,csv,statistics as stat
med=stat.median
data={};tags=Counter()
for name in sys.argv[1:]:
    for v in csv.DictReader(open(name)):
        t,q,n,j,c,w,offset,a,y,b,z,*ids=v.values()
        tags[tuple(int(i)>>12 for i in ids)]+=1
        key=(name,int(t),int(q),int(j),int(n),int(c),int(w))
        assert key not in data
        data[key]=tuple(map(float,(a,y,b,z)))
print('cells',len(data),'tags',tags.most_common(5))
runs=sorted({k[:2]for k in data})
ws=sorted({k[-1]for k in data})
print('late copy − early copy median of paired deltas vs second-subscriber work',*ws)
for s in [0,1]:
    for j in [0,1]:
        for metric in [0,3]:
            print('stream',s,'work',j,'metric',('first','second','producer','whole')[metric])
            def time(r,n,c,w):return data[r+(s,j,n,c,w)][metric]
            def gap(r,n,w):return time(r,n,56,w)-time(r,n,8,w)
            for n in [64,72,96]:
                print('gap',n, *[round(med(gap(r,n,w)for r in runs),1)for w in ws])
            for n in [72,96]:
                print('difference vs',n,*[round(med(gap(r,64,w)-gap(r,n,w)for r in runs),1)for w in ws])
            for n in [64,72,96]:
                print('no follower',n,round(med(time(r,n,0,0)for r in runs),1),'with',*[round(med(time(r,n,c,w)for c in [8,56]for r in runs),1)for w in ws])
            for n in [72,96]:
                print('packed − padded',n,*[round(med(time(r,64,c,w)-time(r,n,c,w)for c in [8,56]for r in runs),1)for w in ws])
