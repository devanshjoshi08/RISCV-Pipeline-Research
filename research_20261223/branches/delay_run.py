from tiles_run import *
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--delay',type=int,nargs='+',default=[0,256])
 p.add_argument('--match',default='.')
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('delay')
 for ds in a.datasets:
  with (ROOT/f'delay-{ds}.csv').open('w') as fo:
   print('name,delay,n,cond,miss,weak,weak_miss,same,same_miss',file=fo)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    for delay in a.delay:
     cmd=[exe,path,*map(str,(width,count,first,delay)),case]
     row=subprocess.check_output(cmd,text=True).strip()
     assert len(row.split(','))==9
     print(row,file=fo,flush=True)
    print(ds,case,flush=True)
if __name__=='__main__':main()
