from run import *
print('name,kb,n,mode,read,write,dirty',flush=True)
for p,name in inputs(sys.argv[1]):
 subprocess.run(['./serial',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000')],check=True)
