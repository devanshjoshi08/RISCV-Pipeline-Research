from simref import *
from collections import Counter
import sys
fields='n c16 c32 c64 c128 full valid32 last repair keep kt priv broken clean r32 prior_hit prior_any prior_private stable rank16 rank64 rank_more absent unseen lastboth'.split()
def inputs(ds):
 if ds.startswith('cbp'):
    for name,p,_,count,*rest in cases(ds):yield name,p,0,count
 else:
    for r in csv.DictReader((EX/'frontend'/(ds+'_census.csv')).open()):
       name=r['name'];p=EX/'scratch/edges'/ds/(name+'.edge')
       assert sha(p)==r['edge_sha256']
       yield name,p,64,int(r['instructions'])
def main():
 home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run(['c++','-O3','-std=c++20','-I'+home+'/include','-L'+home+'/lib','returns.cc','-lz','-llzma','-lzstd','-o','temp/returns'],check=True)
 print('suite rows roi',*fields)
 for ds in sys.argv[1:]:
   total=Counter()
   with open('returns-'+ds+'.csv','w') as f:
      print('case,roi,'+','.join(fields),file=f)
      for name,path,width,count in inputs(ds):
        row=subprocess.check_output(['temp/returns',path,str(width),str(count)],text=True).strip()
        q=Counter(dict(zip(fields,map(int,row.split(',')))))
        assert q['n']>=q['c32'] and q['c32']==q['absent']+q['r32']+q['rank16']+q['rank64']+q['rank_more']
        q['roi']=count-count//3;q['rows']=1;total.update(q)
        print(name,q['roi'],row,sep=',',file=f)
   print(ds,total['rows'],total['roi'],*[total[k] for k in fields],flush=True)
if __name__=='__main__':main()
