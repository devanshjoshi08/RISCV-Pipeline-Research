from tiles_report import byfile,Counter
import sys
def compare(ds):
 allnames={}
 for label in ('C1','small','large'):
   allnames[label]=byfile('tiles-%s-%s.csv'%(label,ds))
 def misses(row,correct=False):
    return row['misses']-int(correct)*(row['wins']-row['losses'])
 total=Counter()
 print('name,count,base,small,large,base_C1,small_C1,base_C1_vs_large,small_C1_vs_base')
 def show(n,d):print(n,*[d[k] for k in ['count','base','small','large','base_C1','small_C1']],d['large']-d['base_C1'],d['base']-d['small_C1'],sep=',')
 for n in allnames['C1']:
   s,b,l=[allnames[k][n] for k in ('small','C1','large')]
   x=b['cross',0]
   assert x['branches']==s['cross',0]['branches']==l['cross',0]['branches']
   r=Counter(count=x['count']-x['start'],base=misses(x),small=misses(s['cross',0]),large=misses(l['cross',0]),base_C1=misses(b['cross',1],True),small_C1=misses(s['cross',1],True))
   total.update(r);show(n,r)
 show('ALL',total)
 return total
if __name__=='__main__':
 for ds in sys.argv[1:]:compare(ds)
