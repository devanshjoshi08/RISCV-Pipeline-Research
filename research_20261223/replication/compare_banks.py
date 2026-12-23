from pathlib import Path
import statistics,csv
rows=list(csv.DictReader((Path(__file__).resolve().parent/'banks.csv').open()))
for stage in dict.fromkeys(r['stage']for r in rows):
    print(stage,'loss/1000 raw-L all-ways / same-line / one-read, win vs warm_linear, median gain vs warm_linear')
    data=[r for r in rows if r['stage']==stage]
    base={r['trace']:r for r in data if r['policy']=='warm_linear'}
    for k in dict.fromkeys(r['policy']for r in data):
       v=[r for r in data if r['policy']==k]
       def rate(r,f='set_loss'):return 1e3*int(r[f])/int(r['loads'])
       gain=[rate(base[r['trace']])-rate(r)for r in v]
       print(k,*[round(statistics.mean(rate(r,f)for r in v),2)for f in ['set_loss','line_loss','unique_loss']],sum(x>0 for x in gain),round(statistics.median(gain),2))
