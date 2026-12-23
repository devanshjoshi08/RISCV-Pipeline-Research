from collections import Counter,defaultdict
import sys,csv
def load(path,group=lambda r:'all',splits=('0','1')):
 d=defaultdict(Counter)
 for r in csv.DictReader(open(path)):
    if r['split'] not in splits:continue
    k=group(r); del r['name']
    for x,v in r.items():d[k][x]+=int(v)
 return d
def printg(d):
 print('group  TAGE   first%  all-uniform all-ucold all-cal    TAGE_known   monoGain calGain')
 for k,g in sorted(d.items()):
    print('%14s %6d %5.1f%% %6d %6d %6d    %6d  %6d %6d'%(k,g['base'],100*(g['base']-g['seen_wrong'])/max(1,g['base']),g['base']-g['uniform'],g['base']-g['uniformcold'],g['base']-g['cal'],g['known'],g['known']-g['knownmono'],g['known']-g['knowncal']))
if __name__=='__main__':
 for p in sys.argv[1:]:
    print(p);printg(load(p)); printg(load(p,lambda r:r['kind']))
