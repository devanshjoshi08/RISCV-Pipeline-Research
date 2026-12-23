from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,kind,gate,request,allowed,span,loads,grants,ready,store,prior,rfo,primary,equal,invert',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/witness'),file,id.replace(':',','),n,warm],check=True)
