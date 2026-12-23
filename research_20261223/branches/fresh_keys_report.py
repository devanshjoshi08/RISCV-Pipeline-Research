from collections import Counter
import csv
def data():
 rows={}
 for r in csv.DictReader(open('fresh_keys.csv')):
   k=r['case'],int(r['style']),int(r['seed']),int(r['mode'])
   rows[k]=Counter({a:int(v)for a,v in r.items() if a not in ('case','model','digest')})
 return rows
def report(rows):
 print('style seed N base owner unchecked delta_owner delta_unchecked owner_wins unchecked_wins')
 for style in (0,1):
    for seed in (-1,0,1):
      a=[(name,z,rows[name,style,seed,3],rows[name,style,seed,4]) for (name,s,r,m),z in rows.items()if (s,r,m)==(style,seed,0)]
      stats=[sum((row[i]for row in a),Counter())for i in [1,2,3]]
      b,c,d=(z['error']for z in stats)
      print(style,seed,stats[0]['n'],b,c,d,b-c,b-d,*[sum(row[i]['error']<row[1]['error']for row in a)for i in (2,3)])
if __name__=='__main__':report(data())
