from pathlib import Path
import csv,subprocess,sys,os,statistics
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'frontend'
exe=ROOT/'scratch/bin/residency'
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',D/'residency.cc','-o',exe],check=True)
for dataset in sys.argv[1:] or ['server','spec26','gtrace_v2']:
    p=D/(dataset+'_residency.csv')
    with p.open('w') as f:
        f.write('trace,measured,l1,config,entries,latency,runs,blocks,miss,kernel,l2miss,pbhit,late,bubbles,reads,words,fills,writes,links,stale\n');f.flush()
        for a in [128,512]:
            for r in csv.DictReader((D/(dataset+'_census.csv')).open()):
                edge=ROOT/'scratch/edges'/dataset/(r['name']+'.edge')
                subprocess.run([exe,edge,r['name'],r['instructions'],str(a)],stdout=f,check=True)
    rows=list(csv.DictReader(p.open()))
    print(dataset,'equal trace mean per 1000 instructions')
    for entries in ['128','512']:
        keys=['l2miss','pbhit','late','bubbles','reads','words','fills','writes','stale']
        print('l1 mode',*keys,'winning_traces')
        base={r['trace']:int(r['bubbles']) for r in rows if r['l1']==entries and r['config']=='base'}
        for h in dict.fromkeys(r['config'] for r in rows):
            v=[r for r in rows if r['l1']==entries and r['config']==h]
            def rate(k):return round(statistics.mean(1000*int(r[k])/int(r['measured']) for r in v),2)
            print(entries,h,*[rate(k) for k in keys],sum(int(r['bubbles'])<base[r['trace']] for r in v),flush=True)
