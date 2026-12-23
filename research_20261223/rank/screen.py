from pathlib import Path
import csv,os,subprocess,sys
root=Path(__file__).resolve().parents[1]
bin=root/'scratch/rank/screen'
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Wall','-Wextra',root/'rank/screen.cc','-o',bin],check=True)
group=sys.argv[1] if len(sys.argv)>1 else 'cbp00'
s='case,age,delay,pc,model,partial,misses,offers,fixed_all,broke_all,chosen,fixed,broke,exclusive_oracle,bdp_oracle'
p=root/'rank'/(group+'_screen.csv')
with p.open('w') as f:
    f.write(s+'\n');f.flush()
    for r in csv.DictReader((root/'rank'/(group+'.csv')).open()):
        raw=bin.parent/(r['case']+'.dat')
        for age,delay in [(64,64),(32,64),(128,128)]:
            subprocess.run([bin,raw,r['case'],str(age),str(delay)],stdout=f,check=True)
rows=[r for r in csv.DictReader(p.open()) if r['pc']=='0x0']
for a in ['64','32','128']:
    print(a,'N baseline offered saved hurt fixed broke net')
    for k in dict.fromkeys(r['model']for r in rows):
        data=[r for r in rows if r['age']==a and r['model']==k]
        def total(f):return sum(int(r[f])for r in data)
        print(k,*[total(i)for i in ['partial','misses','offers','fixed_all','broke_all','fixed','broke']],total('fixed')-total('broke'))
