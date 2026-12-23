from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,mode,miss1,miss2,dram,stmiss,stdeep,from_write,canforward,no_overlap,split,held,helddeep,chain,cycles,flat,d384,gated',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/writecheck'),file,id.replace(':',','),n,warm],check=True)
