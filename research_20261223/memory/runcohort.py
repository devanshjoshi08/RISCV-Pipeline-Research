from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm,cfg=sys.argv[1:4]
  print('stage,trace,measured,policy,cycles,gain,misses,selected,cost,mid,far,deep,single,restore,hidden,hidden_cost,headless,saved',flush=True)
  filters=sys.argv[4:]
  for case in allinputs(False):
    id,file=case.split('=')
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/cohort'),file,id.replace(':',','),n,warm,cfg],check=True)
