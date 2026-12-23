from pathlib import Path
import csv,subprocess,sys,os,statistics
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'frontend'
exe=ROOT/'scratch/bin/placement'
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',D/'placement.cc','-o',exe],check=True)
for dataset in sys.argv[1:] or ['server','spec26']:
    p=D/(dataset+'_placement.csv')
    with p.open('w') as f:
        f.write('trace,measured,l1,l2,policy,miss,hit,kernel,kernel_hit,broken,adj,row4,row8,any4,any8,next4,previous_hit,markov,log1,log4,log8,after_call,after_ret,after_cond\n');f.flush()
        for a,b in [(128,8192),(512,8192)]:
            for r in csv.DictReader((D/(dataset+'_census.csv')).open()):
                edge=ROOT/'scratch/edges'/dataset/(r['name']+'.edge')
                subprocess.run([exe,edge,r['name'],r['instructions'],str(a),str(b)],stdout=f,check=True)
    rows=list(csv.DictReader(p.open()))
    print(dataset,'equal trace mean per 1000 instructions')
    for entries in ['128','512']:
        for h in range(6):
            v=[r for r in rows if r['l1']==entries and int(r['policy'])==h]
            def rate(k):return round(statistics.mean(1000*int(r[k])/int(r['measured']) for r in v),3)
            keys=['miss','hit','kernel_hit','adj','any4','any8','next4','markov','log1','log4','log8','after_call','after_ret','after_cond']
            if not h:print('l1 mode',*keys)
            print(entries,h,*[rate(k) for k in keys],flush=True)
