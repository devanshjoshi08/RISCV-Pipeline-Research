import csv,sys
for path in sys.argv[1:]or['smol_cost.csv','qwen_cost.csv']:
 q=list(csv.DictReader(open(path))); print(path,'W A variant same%, nonzero baseline%, delta%, baseline÷delta sparse/digits, cheaper pairwise oracle extra solve saving %, pair saving %, pair quad and oct and block')
 for w,a in [('8','8'),('8','4'),('4','4')]:
  for name in ('same','early','recent','other','shift8','repeat','unrelated'):
   g=[r for r in q if r['variant']==name and r['W']==w and r['A']==a]
   if not g:continue
   def total(k):return sum(int(r[k])*int(r['out'])for r in g)
   count=sum(int(r['n'])*int(r['width'])*int(r['out'])for r in g)
   same=sum(int(r['same'])*int(r['width'])*int(r['out'])for r in g)
   def gain(k,pair=True):
      save=sum(max(0,int(r['b_'+k])-int(r['d_'+k]))*int(r['out'])for r in g)
      den=total('b_'+k)+(total('a_'+k)if pair else 0)
      return 100*save/max(den,1)
   def ratio(k):return total('b_'+k)/max(total('d_'+k),1)
   print(w,a,name,*[round(v,3)for v in (100*same/count,100*total('b_nonzero')/count,100*total('d_nonzero')/count,ratio('nonzero'),ratio('digits'),gain('nonzero',False),gain('nonzero'),gain('quads'),gain('octs'),gain('blocks'))])
