"""The 26 fixed RV32 programs, each counted once. Do not weight by test length."""
import csv,sys
from results import load,pct
out=csv.writer(sys.stdout,lineterminator='\n')
labels=['ct30','ct31','ct35','ct36','ct37','cl30','cl31','wg30','wg31','wg35','wg36']
out.writerow(['cohort','program','instructions','conditional','ct_delta_pct','wg_delta_pct','ct_clear_delta_pct']+
             [m+'_'+field for m in labels for field in ['cycles','direction_miss','memory_recoveries']])
for cohort in ['Dev','New']:
    d=load('e27/guard'+cohort+' e30/gehl'+cohort)
    clear=load('e29/clear'+cohort)
    assert sorted(d)==sorted(labels)
    for prog in sorted(d['ct31']):
        base=d['ct30'][prog]
        assert all(d[k][prog]['sha256']==base['sha256'] for k in d)
        assert clear['ct30'][prog]['sha256']==base['sha256']
        def delta(data,key):return f"{100*(pct(data[key+'31'][prog],data[key+'30'][prog])-1):.5f}"
        out.writerow([cohort,prog,base['instructions'],base['conditional'],delta(d,'ct'),delta(d,'wg'),delta(clear,'ct')]+
                     [d[k][prog][v] for k in labels for v in ['cycles','direction_miss','memory_recoveries']])
