import sys,csv,statistics,itertools
denom=sys.argv[2] if len(sys.argv)>2 else '1'
print('name               sites% cost%   all%  link% other% attrib%  pc% phase% linkedA% linkedB%')
vals=[]
for key,it in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:r['name']):
 rows={r['mode']:r for r in it if r['denom']==denom}
 if 'phase' not in rows:continue
 r=rows['all'];T=int(r['base']);B=int(r['bp'])
 if T-B<1000: continue
 def val(mode,k):return int(rows[mode][k])
 def score(mode):return val(mode,'interaction')*100/T
 attrib=(score('linked')+score('all')-score('other'))/2
 data=[100*val('linked','selected')/max(1,val('all','selected')),100*val('linked','scaled')/max(1,val('all','scaled')),score('all'),score('linked'),score('other'),attrib,score('pc'),score('phase'),100*(T-val('linked','mem'))/T,100*(B-val('linked','both'))/T]
 vals.append(data)
 print(f'{key[:17]:17s}',*(f'{x:6.2f}' for x in data))
for fn in [statistics.mean,statistics.median]:
 print(f'{fn.__name__:17s}',*(f'{fn(col):6.2f}' for col in zip(*vals)))
