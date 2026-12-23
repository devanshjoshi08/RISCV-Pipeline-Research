from pathlib import Path
import csv,subprocess,sys,os,statistics
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'frontend'
exe=ROOT/'scratch/bin/transfer'
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',D/'transfer.cc','-o',exe],check=True)
for dataset in sys.argv[1:] or ['server','spec26']:
    p=D/(dataset+'_transfer.csv')
    with p.open('w') as f:
        f.write('trace,measured,entries,history,miss,indirect,return,direct,first_taken_direct,prior_shape,prior_remote,last_cross_issued,last_cross_hit,last_remote_hit,first_taken_remote_hit,last_same_abs_hit,last_same_pc_hit\n');f.flush()
        for r in csv.DictReader((D/(dataset+'_census.csv')).open()):
            edge=ROOT/'scratch/edges'/dataset/(r['name']+'.edge')
            subprocess.run([exe,edge,r['name'],r['instructions'],'500000'],stdout=f,check=True)
    rows=list(csv.DictReader(p.open()))
    print(dataset,'per-1000 averages across traces, below')
    for entries in ['128','4096','8192','16384']:
        for h in ['0','1','2','3','4']:
            v=[r for r in rows if r['entries']==entries and r['history']==h]
            def rate(k):return round(statistics.mean(1000*int(r[k])/int(r['measured']) for r in v),4)
            print(entries,h,*[rate(k) for k in ['miss','direct','first_taken_direct','prior_remote','last_cross_issued','last_cross_hit','last_remote_hit','first_taken_remote_hit','last_same_abs_hit','last_same_pc_hit']],flush=True)
