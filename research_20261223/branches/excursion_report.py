import sys,csv,collections,statistics
def report(files):
 sums=collections.defaultdict(collections.Counter)
 rows=collections.defaultdict(dict)
 for f in files:
   ds=f.rsplit('-',1)[-1].split('.')[0]
   for r in csv.DictReader(open(f)):
     name,mode,pc=r.pop('case'),r.pop('mode'),r.pop('pc')
     z={k:int(v) for k,v in r.items()}
     sums[mode].update(z)
     rows[ds,name][mode]=(z,pc)
 for mode,d in sorted(sums.items(),key=lambda it:-it[1]['net']):
   print('%18s %+6d/%6d  flips %6d  sites %5d'%(mode,d['net'],d['miss'],d['flips'],d['sites']))
 print('case,miss,basic,all,top')
 for (ds,c),r in rows.items():
   a=r['choose_basic'][0];b=r['choose_full'][0]
   best=sorted([(z['net'],m,z['top'],z['topmiss'],pc) for m,(z,pc) in r.items() if not m.startswith('choose')],reverse=True)[:3]
   print(ds,c,b['miss'],a['net'],b['net'],best)
if __name__=='__main__':report(sys.argv[1:])
