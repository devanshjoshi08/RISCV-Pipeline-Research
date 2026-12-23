from tiles_run import *
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--match',default='.')
 p.add_argument('--label',default='X')
 a=p.parse_args()
 exe=ROOT/'temp/witness'
 for ds in a.datasets:
  with (ROOT/f'witness-{a.label}-{ds}.csv').open('w') as out:
   print('trace,gen,seed,model,total,prior,miss,drift,alloc,write,blocked,overridden,separable',file=out)
   for case,path,width,count,signature,total,first in series(ds):
    if not re.search(a.match,case):continue
    cmd=[exe,path,case,*map(str,(width,count,first))]
    records=subprocess.check_output(cmd,text=True).strip().splitlines()
    assert len(records)==14,(case,len(records))
    print(*records,sep='\n',file=out);out.flush()
    print(ds,case,flush=True)
if __name__=='__main__':main()
