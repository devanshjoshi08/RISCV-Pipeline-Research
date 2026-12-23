from tiles_run import *
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--name',default='C1')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--capacity',type=int,default=4096)
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('pag')
 for ds in a.datasets:
  name='pag-%s-%s'%(a.name,ds)
  compare=ROOT/('tiles-C1-%s.csv'%ds)
  prev={row['name']:row for row in csv.DictReader(compare.open()) if row['mode']=='cross' and row['closed']=='0'} if compare.exists() else {}
  with (ROOT/(name+'.csv')).open('w') as fo:
   print('name,model,policy,branches,misses,tile_wins,tile_losses,offered,wins,losses,both,reads,writes',file=fo)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    cmd=[exe,path,*map(str,[width,count,first,a.delay,a.capacity]),case]
    rows=subprocess.check_output(cmd,text=True).strip().splitlines()
    assert len(rows)==36
    for r in rows:
     z=r.split(',')
     assert len(z)==13
     if case in prev and a.delay==64:
      assert z[3:7]==[prev[case][key] for key in ('branches','misses','wins','losses')],(r,prev[case])
     print(r,file=fo)
    print(ds,case,flush=True)
    fo.flush()
if __name__=='__main__':main()
