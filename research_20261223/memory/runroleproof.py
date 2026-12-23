from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,depth,strict,n,solo,training,constrained,noise,total,bad,some,exact,last,ordered,derived,forced,other,cert,named',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if file.endswith('.gz'):continue
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/roleproof'),file,id.replace(':',','),n,warm],check=True)
