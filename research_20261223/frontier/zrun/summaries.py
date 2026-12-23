import csv,sys
data=list(csv.DictReader(open(sys.argv[1])))
print('name,level,width,seq,bytes_per_seq,bind,carry,maxbind,external,depth1,depth64,depth512,depth4096,depth65536,ideal,latebytes,delayedpct')
for h in ('4','8'):
 for tag,level in dict.fromkeys((r['name'],r['level'])for r in data):
  g=[r for r in data if r['name']==tag and r['width']==h and r['level']==level]
  r=g[-1]
  def f(x):return int(r[x])
  print(tag,level,h,f('sequences'),round(f('raw')/f('sequences'),1),f('bind'),f('carry'),f('max_bind'),round(f('cross_bytes')/f('raw'),3),*[round(float(q['speed']),3)for q in g],round(float(r['ideal']),3),round(f('late_bytes')/f('raw'),3),round(f('stalled')/f('sequences'),3),sep=',')
