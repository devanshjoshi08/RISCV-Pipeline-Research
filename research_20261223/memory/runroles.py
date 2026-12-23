from runskew import *
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm=sys.argv[1:3]
  print('stage,trace,count,total,simple,stable,eligible,changed,monodata,first,last,mid,exclude,xfirst,xlast,xmid,bad,mixed,addr_bad,allbut,heldout,inconsistent,label_bad,data_bad,ea_edges,forced,disjoint,moving',flush=True)
  filters=sys.argv[3:]
  for case in allinputs(False):
    id,file=case.split('=')
    if file.endswith('.gz'):continue
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/roles'),file,id.replace(':',','),n,warm],check=True)
