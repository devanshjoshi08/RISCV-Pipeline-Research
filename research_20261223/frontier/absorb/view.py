import csv,sys
def report(q,name):
 def total(k):return sum(int(r[k])for r in q)
 def rate(k):
  if k in ('lanes','noop','zero'):d=total('terms')*(64 if k=='lanes' else 1)
  elif k.endswith('rows32'):
   d=sum(sum(n//32 for n in range(max(128,int(r['len'])-240),int(r['len'])+1,16))*(3 if r['D']=='576' else 2)for r in q)
  elif k.endswith('rows16'):d=total('heads')//16
  elif k.endswith('16'):d=total('heads')*4
  elif k.endswith('32'):d=total('heads')*2
  else:d=total('heads')
  return 100*total(k)/d
 print(name,*(f'{rate(k):.4f}'for k in fields))
fields='lanes noop zero row cert seg16 cert16 seg32 cert32 rows16 certrows16 rows32 certrows32 fp16 i8'.split()
print('model/origin/scope',*fields)
for file in (sys.argv[1:] or ['smol.csv','qwen.csv']):
 q=list(csv.DictReader(open(file)))
 for name in ['dramatic','cpp','json','same']:
  z=[r for r in q if r['seq']==name]
  report(z,file+' '+name)
  report([r for r in z if r['len']=='1024'],file+' '+name+' long')
 report([r for r in q if r['seq']!='same'],file+' w/o same')
