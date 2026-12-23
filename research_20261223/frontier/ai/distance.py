from run import *
print('name,width,merge,kb,n,mode,read,write,dirty,bypass',flush=True)
for p,name in inputs(sys.argv[1]):
 if len(sys.argv)>2 and not any(name.startswith(x) for x in sys.argv[2:]):continue
 for w,m in [(1,0),(1,32),(64,0)]:
  subprocess.run(['./distance',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000'),str(w),str(m)],check=True)
