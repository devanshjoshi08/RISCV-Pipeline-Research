from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,exact,gate,kind,span,loads,grants,late,merge,clipped,early,fwd,lost',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/helpermem'),file,id.replace(':',','),n,warm],check=True)
