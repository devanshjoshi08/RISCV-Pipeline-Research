from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm,ways,degree=sys.argv[1:5]
  print('stage,trace,measured,ways,degree,gated,policy,cycles,misses,triggers,issued,hit,prior,beats,saved',flush=True)
  filters=sys.argv[5:]
  for case in allinputs(False):
    id,file=case.split('=')
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/spatial'),file,id.replace(':',','),n,warm,ways,degree],check=True)
