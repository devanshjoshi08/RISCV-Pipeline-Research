"""Report policy disagreement by generator, including ties and unsuppressed controls."""
from pathlib import Path
import csv,statistics,sys
D=Path(__file__).resolve().parent
def analyze(panel):
    data=list(csv.DictReader((D/(panel+'_actions.csv')).open()))
    traces={r['trace']for r in data}
    seeds=range(5 if panel=='pilot'else 3)
    assert len(traces)==(9 if panel=='pilot'else 37) and len(data)==len(seeds)*len(traces)*18
    for kind in (1,3,5):
        print(panel,'kind',kind,'mode : seeds pooled savings, mean directions changed, eligible, strict flips, ties, per-seed flips, cases ever flipped')
        for mode in (0,8,4):
            paired=[]
            for k in [kind,kind+1]:
                v=[r for r in data if int(r['mode'])==mode and int(r['kind'])==k]
                assert len({(r['trace'],int(r['seed']))for r in v})==len(traces)*len(seeds)
                paired.append(v)
            x,y=paired
            assert all((i['trace'],i['seed'],i['base'],i['first'])==(j['trace'],j['seed'],j['base'],j['first'])for i,j in zip(x,y))
            if mode==4:assert all(all(i[k]==j[k]for k in ['suppressed','eligible','diff','bank_diff','sum_diff','delta'])for i,j in zip(x,y))
            keep=[(i,j)for i,j in zip(x,y)if int(i['suppressed'])>0]
            assert all(int(j['suppressed'])>0 for i,j in keep)
            assert all(int(i['delta'])==int(i['base'])-int(i['alter'])for i in x+y)
            stats=lambda v,h:tuple(sum(int(r[h])for r in v if int(r['seed'])==s)for s in seeds)
            flips=[i for i,j in keep if int(i['delta'])*int(j['delta'])<0]
            ties=sum(int(i['delta'])*int(j['delta'])==0 for i,j in keep)
            print(mode,*[stats(v,'delta')for v in paired],*[round(statistics.mean(stats(v,'diff')))for v in paired],len(keep),len(flips),ties,[sum(int(r['seed'])==s for r in flips)for s in seeds],len({r['trace']for r in flips}))
if __name__=='__main__':
    for panel in sys.argv[1:]or ['pilot','transfer']:analyze(panel)
