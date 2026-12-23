from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,depth,strict,n,stores,dupes,eligible,checked,mismatch,noise,total,bad,falsemask,falsedata,gen,exact,data,moved',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if not file.endswith('.gz'):continue
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/proofarm'),file,id.replace(':',','),n,warm],check=True)
