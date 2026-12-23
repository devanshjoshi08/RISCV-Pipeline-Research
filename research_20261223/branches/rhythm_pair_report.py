from collections import Counter,defaultdict
import csv,sys,gzip
def summarize(path,model='changing'):
 singles=defaultdict(Counter);pairs=defaultdict(Counter);delta=defaultdict(Counter)
 for r in csv.DictReader(gzip.open(path,'rt')):
   if r['model']!=model:continue
   key=r['name'],r['pc'];tag=key+(r['source'],)
   x,y=int(r['source_count']),int(r['projected'])
   k=Counter(wins=int(r['win']),losses=1-int(r['win']),net=2*int(r['win'])-1,same=int(x==y))
   singles[key].update(k);pairs[tag].update(k)
   delta[tag][y-x]+=1
 print(path,model,'saved',sum(v['net'] for v in singles.values()))
 for k,s in sorted(pairs.items(),key=lambda x:-x[1]['net'])[:12]:
    print(*k,'net',s['net'],'of',s['wins']+s['losses'],'common',delta[k].most_common(2))
 return singles,pairs,delta
if __name__=='__main__':
 for f in sys.argv[1:]:summarize(f)
