from collections import Counter
import csv
def groups():
 data={(r['case'],int(r['style']),int(r['mode'])):Counter({k:int(v)for k,v in r.items()if k not in ('case','digest','model')})for r in csv.DictReader(open('freshness.csv'))}
 for style in range(3):
    pairs=[(name,ref,data[name,x,3])for(name,x,m),ref in data.items()if x==style and m==0]
    yield style,pairs
def report(name,ref,z):
 print(name,ref['n'],ref['error'],z['error'],ref['error']-z['error'],*[ref[k]for k in 'evicted priorlower replaced mainbank prediction confidence authority altdir bindiff'.split()],round(100*z['full']/z['n'],3))
if __name__=='__main__':
 print('id N err_ref err_owner only_saved evicted later replaced head dir conf hc alt effect full_approx%')
 for style,rows in groups():
   report(style,sum((a for _,a,_ in rows),Counter()),sum((b for _,_,b in rows),Counter()))
   if style==0:
      for name,a,b in rows:report(name,a,b)
