from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,mode,n,rounds,empty,noise,signals,derived,tokens,conflicts,sp,spbad,whole,dupe,total,bad,exclude,exact,data,moved,forced',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if file.endswith('.gz'):continue
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/propagate'),file,id.replace(':',','),n,warm],check=True)
