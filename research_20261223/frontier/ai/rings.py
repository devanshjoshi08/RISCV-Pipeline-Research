from run import *
print('name,width,kb,n,refs,owned,dual,changed,mode,read,write,dirty,special',flush=True)
for p,name in inputs(sys.argv[1]):
 for w in sys.argv[2:] or ['1']:
  subprocess.run(['./rings',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000'),w],check=True)
