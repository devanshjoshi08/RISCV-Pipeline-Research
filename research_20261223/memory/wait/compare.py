from pathlib import Path
import csv,statistics,collections,sys
root=Path(sys.argv[1]) if sys.argv[1:] else Path('data')
def read(name):
   with (root/(name+'.csv')).open()as f:
      raw=list(csv.DictReader(f))
   h=collections.defaultdict(dict);obs={}
   for s in raw:
      d={k:int(v) for k,v in s.items()};j=d['variant'];rep=d['rep']
      length=1 if j<5 else 5
      key=(d['hits'],d['mask'],d['delta'],length)
      h[key].setdefault(j%5,{})[rep]=d['ns']/d['n']
      witness=(d['initial'],d['aliases'],d['result'])
      assert obs.setdefault(key+(rep,),witness)==witness
   for g in h.values():
      assert set(g)==set(range(5)) and all(set(x)==set(range(11))for x in g.values())
   return h,obs
def compact(table,key):
   h=table[key];means=[statistics.median(x.values()) for _,x in sorted(h.items())]
   estimates=[statistics.median([h[r][s]/h[r+1][s] for s in h[r]])for r in (1,3)]
   return ' '.join(f'{x:.3f}' for x in means+estimates)
print('First store, delayed store, load. Outputs are direct early late indexEarly indexLate pairedRatios')
for a in [4,8]:
 for b in [4,8]:
  for c in [4,8]:
    name='m5_receipt' if a==b==c==8 else f'm5_{a}_{c}_{b}' if a==4 else f'm5_{c}_{b}'
    h,obs=read(name)
    for key,(init,hits,out) in obs.items():
       assert hits==obs[key[:2]+(0,)+key[3:]][1] or key[2]==1
       gain=(hits*key[2])if a==b==c==8 or key[2]==1 else 0
       if c==8 and b==8 and a==4:gain=hits*key[2]
       assert out==init+30000+gain,(a,b,c,key,init,hits,out,gain)
    for length in [1,5]:
       print('width',a,b,c,length,compact(h,(63,0,2**32,length)))
for folder in ['','m5repeat/']:
   ref=read(folder+'m5_edge0')[1]
   for b in range(8):
       h,w=read(folder+'m5_edge'+str(b));assert w==ref
       print('edges',folder,b,compact(h,(63,1,0,1)),compact(h,(63,1,0,5)))
for seed in ['982134','7331','540190','457771','119591']:
   h,refs=read(f'm5_unused_{seed}')
   print('unused',seed,compact(h,(63,1,0,1)),compact(h,(63,1,0,5)))
   if seed in ['982134','7331']:
      for mode in ['unused4','used4']:
         h,w=read(f'm5_{mode}_{seed}');assert w==refs
         print(mode,seed,compact(h,(63,1,0,1)),compact(h,(63,1,0,5)))
for seed in ['82407','31115','54019']:
   ref=read(f'm5_class0_{seed}')[1]
   for b in range(8):
      h,w=read(f'm5_class{b}_{seed}');assert w==ref
      print('class',seed,''.join('D'if b&i else 'X'for i in [1,2,4]),compact(h,(63,1,0,1)),compact(h,(63,1,0,5)))
