#!/usr/bin/env python3
from run import cases,base,subprocess,time
import collections,csv,os
if __name__=='__main__':
    focus={'602.gcc_s-734B':[(0x40f705,'RCX'),(0x40f560,'EAX')],'GMS-gms.triangle_count.soc':[],'627.cam4_s-573B':[],
           '657.xz_s-2302B':[],'Ligra-ligra_Triangle.com':[]}
    mask={'602.gcc_s-734B':1<<9,'GMS-gms.triangle_count.soc':(1<<10)|(1<<8),'627.cam4_s-573B':1<<3,
          '657.xz_s-2302B':0,'Ligra-ligra_Triangle.com':0}
    seen=set()
    with (base/'ablate.csv.tmp').open('w') as out:
        f=csv.writer(out)
        f.writerow(['name','experiment','map','tage','bimodal','gshare','oraclebranch','oraclel1','next','two','stride','temporal'])
        for suite in ('graph','spec17'):
            for p,name in cases(suite):
                if name not in focus:continue
                seen.add(name);tests=[]
                for pc,label in focus[name]:tests.append(('drop_'+label,{'DROP_PC':str(pc)},4))
                if mask[name]:
                    for label,m in [('only',mask[name]),('except',0xfffff^mask[name])]:
                        tests.append((label,{'MAPPED':str(m)},0))
                else:
                    for j in range(3,19):tests.append(('only'+str(j),{'MAPPED':str(1<<j)},0))
                for e,env,drop in tests:
                    res=subprocess.run([base/'choices',p,name,suite,'1000000','150000','1',str(drop)],check=True,capture_output=True,text=True,env={**os.environ,**env})
                    d=collections.defaultdict(list)
                    for r in csv.DictReader(res.stdout.splitlines()):d[r['map']].append(int(r['cycles']))
                    for mode,q in d.items():f.writerow([name,e,mode,*q])
                    out.flush()
                print(name,len(tests),flush=True)
    assert seen==set(focus)
    (base/'ablate.csv.tmp').replace(base/'ablate.csv')
