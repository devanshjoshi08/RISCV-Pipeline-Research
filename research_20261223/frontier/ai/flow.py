from run import *
print('name,n,kb,width,ipc,jitter,depth,retire,fill,issuelearn,mode,refs,owned,dual,pfissued,cold,wait,merge,pffill,pflate,pftimely,pfdiscard,wb,overflow,peak',flush=True)
for p,name in inputs(sys.argv[1]):
 if len(sys.argv)>2 and not any(name.startswith(x) for x in sys.argv[2:]):continue
 for w in os.getenv('WIDTH','1').split(','):
  subprocess.run(['./flow',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000'),w],check=True)
