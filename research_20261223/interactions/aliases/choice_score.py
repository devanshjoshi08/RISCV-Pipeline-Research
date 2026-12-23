#!/usr/bin/env python3
from timing_score import *
from itertools import combinations
POLICIES=['tage','bimodal','gshare','oraclebranch','oraclel1','next','two','stride','temporal']
PREFS=['next','two','stride','temporal']
MAPS=['raw','byte','full']
def choices(file,check=True):
    d=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(dict)))
    for r in csv.DictReader(open(base/file)):
        k=group(r.pop('suite'),r['name']);name=r.pop('name');m=r.pop('map');a=r.pop('policy')
        d[k][name][m][a]={j:int(x) for j,x in r.items()}
    old=read(base/'timing.csv')
    for k,q in d.items():
        for name,y in q.items():
            if len(y)<3 or len(y['full'])<9:continue
            for p in POLICIES:
                for key in ('errors','issued','matched'):assert len({y[a][p][key] for a in MAPS})==1
            for a in MAPS:
                z=y[a]['tage']
                if check and z['roi']==850000 and z['fold']==1 and not z['drop'] and z['penalty']==12:
                    for p,m in [('tage','cycles'),('oraclebranch','perfect'),('oraclel1','l1')]:
                        assert old[k][name][a][m]==y[a][p]['cycles'],(k,name,a,m)
            if k=='spec26':assert all(y[a]==y['raw'] for a in MAPS)
    return d
def speed(y,m,a,b):return 100*(y[m][a]['cycles']/y[m][b]['cycles']-1)
def program(k,n):return n.split('-')[0] if k=='spec17' else n
def pairs():
    return [('bimodal','tage'),('gshare','tage'),('bimodal','gshare')]+[('tage',b) for b in ['oraclebranch','oraclel1']+PREFS]+list(combinations(PREFS,2))
if __name__=='__main__':
 for f in sys.argv[1:] or ['choices.csv']:
    ss=choices(f)
    flips=[];marked=[];coarse=[]
    for k,q in ss.items():
        print(k,len(q))
        for a,b in pairs():
            ps=collections.defaultdict(list)
            for n,y in q.items():
                if len(y)<3 or len(y['full'])<9:continue
                z=[speed(y,m,a,b) for m in MAPS]
                ps[program(k,n)].append(z)
                if z[0]*z[1]<0:flips.append((min(abs(z[0]),abs(z[1])),n,a,b,z))
                if z[0]>0.5 and z[1]<z[0]*.4:marked.append((z[0]-z[1],n,a,b,z))
                coarse.append((abs(z[1]-z[2]),n,a,b,z))
            if not ps:continue
            pts={u:[s.mean(z[i] for z in v) for i in range(3)] for u,v in ps.items()}
            means=[s.mean(y[i] for y in pts.values()) for i in range(3)]
            counts=sum(z[0]*z[1]<0 and min(abs(z[0]),abs(z[1]))>=.1 for z in pts.values())
            largest=max(pts,key=lambda n:abs(pts[n][0]-pts[n][1]))
            if k in ['GMS','spec17','Ligra']:print(' ',a,b,'means',*[round(t,3) for t in means],'flip',counts,'max change',largest,*[round(v,3) for v in pts[largest]])
    for label,t in [('flips',flips),('loss',marked),('coarse',coarse)]:
        print(label)
        for n,k,a,b,z in sorted(t,reverse=True)[:10]:print(k,a,b,*[round(v,3) for v in z])
