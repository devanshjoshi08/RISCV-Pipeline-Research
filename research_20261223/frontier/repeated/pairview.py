import csv,sys
for name in sys.argv[1:]or['smol_pair.csv','qwen_pair.csv']:
 d=list(csv.DictReader(open(name)))
 print(name,'g variant bits nibbles terms planes scalar g4 as % signed-delta gain, adaptive ±, extra swept pair')
 for g in (16,64):
  for variant in ('early','recent','other','shift8','repeat','unrelated'):
   def read(metric):
    a=[r for r in d if int(r['group'])==g and r['variant']==variant and r['metric']==metric]
    if not a:return []
    def total(k):return sum(int(r[k])*int(r['out']) for r in a)
    return tuple(round(100*x,2)for x in (1-total('diff')/total('direct'),1-total('best')/total('direct'),(total('best')-total('mixed'))/total('direct')))
   print(g,variant,*map(read,('bits','nibbles','terms','planes','scalar','g4')))
