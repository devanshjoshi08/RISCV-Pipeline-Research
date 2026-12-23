from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,misc,mode,variant,predictor,eligible,bad,shorter,unknown,multi,late0,late1,after0,after1,extra0,extra1,wait0,wait1',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if file.endswith('.gz'):continue
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/release'),file,id.replace(':',','),n,warm],check=True)
