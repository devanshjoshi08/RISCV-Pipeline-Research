from simref import *
from stage import stage
import sys,gzip,collections
fields='name pc train mtrain dev mdev test mtest taken pred toggles low med high nlow nmed nhigh first lt4 lt16 lt64 lt256 hot'.split()
def analyze(path):
 group={}
 with gzip.open(path,'rt') as fp:
  for r in csv.DictReader(fp):
    g=group.setdefault(r.pop('name'),collections.Counter())
    pc=r.pop('pc')
    z=collections.Counter({k:int(v) for k,v in r.items()});g.update(z)
    g['static']+=1;g['top']=max(g['top'],z['mtest'])
    g['support']+=z['mtest']*(z['mtrain']>=4 and z['mdev']>=4)
    g['bias']+=min(z['test']-z['taken'],z['taken'])
    g['biasgain']+=max(0,z['mtest']-min(z['test']-z['taken'],z['taken']))
    g['noisy']+=z['mtest']*(z['mtest']>=0.33*z['test'] and z['test']>=128)
    g['fresh']+=z['mtest']*(z['train']==0)
 return group
if __name__=='__main__':
 exe=stage('spectrum')
 for dataset in sys.argv[1:]:
  file=ROOT/(dataset+'-spectrum.csv.gz')
  with file.open('wb') as fout,gzip.GzipFile(fileobj=fout,mode='wb',mtime=0) as fo:
   fo.write((','.join(fields)+'\n').encode())
   for case,path,width,count,signature,total in cases(dataset):
    data=subprocess.check_output([exe,path,str(width),str(count),'64','0',case])
    fo.write(data);print(case,len(data),flush=True)
  group=analyze(file)
  with file.with_suffix('').open('w') as f:
   ks=sorted(set().union(*(g.keys() for g in group.values())))
   print('name',*ks,sep=',',file=f)
   for w,g in sorted(group.items()):print(w,*(g[k] for k in ks),sep=',',file=f)
