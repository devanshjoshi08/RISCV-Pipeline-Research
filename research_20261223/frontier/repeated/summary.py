import csv,sys,statistics
for name in sys.argv[1:]or['smol.csv','qwen.csv']:
 d=list(csv.DictReader(open(name)))
 print(name,'variant weighted exact whole-row, scalar, b4, b16, b32, q8 unscaled/scaled, q4 unscaled/scaled. then key/value complete and b32 from L1+')
 for var in ('same','early','recent','other','shift8','repeat','unrelated'):
  a=[r for r in d if r['variant']==var and r['kind'] in ('qkv','o','up','down')]
  dim=int(a[0]['dim']);kv=192 if dim==576 else 128;ff=1536 if dim==576 else 4864
  factor=lambda r:{'qkv':dim+2*kv,'o':dim,'up':ff*2,'down':dim}[r['kind']]
  total=sum(factor(r)*int(r['width'])*int(r['n'])for r in a)
  def frac(k,t):return sum(factor(r)*int(r[k])*(t or int(r['width']))for r in a)*100/total
  z=[r for r in d if r['variant']==var and int(r['layer'])>0 and r['kind'] in ('key','value')]
  print(var,*[round(frac(k,t),4)for k,t in [('rows',0),('same',1),('b4',4),('b16',16),('b32',32),('q8',32),('q8scaled',32),('q4',32),('q4scaled',32)]],sum(int(r['rows'])for r in z),round(sum(int(r['b32']) for r in z)*32*100/(kv*len(z)*192),4))
