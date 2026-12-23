from tiles_run import *
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--name',default='C2')
 p.add_argument('--shape',choices=['base','small','large'],default='base')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--models',nargs='+',default=['all'])
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('hybrid',shape=a.shape)
 for ds in a.datasets:
  name='hybrid-%s-%s'%(a.name,ds)
  with (ROOT/(name+'.csv')).open('w') as fo:
   print('name,model,closed,count,start,branches,misses,offers,wins,losses,tile_wins,tile_losses,overlap,conflicts,tile_reads,tile_writes,pag_reads,pag_writes',file=fo)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    for model in a.models:
     cmd=[exe,path,*map(str,[width,count,first,a.delay]),model,case]
     rows=subprocess.check_output(cmd,text=True).strip().splitlines()
     assert len(rows)==(11 if model=='all' else 1)
     for r in rows:
      z=r.split(',')
      assert len(z)==18
      print(r,file=fo)
     print(ds,case,model,flush=True)
     fo.flush()
if __name__=='__main__':main()
