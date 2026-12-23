from run import *
print('bytes,merge,refs,name,n,width,kb,'+','.join(f'{k}_{typ}' for k in ['lru','srrip','brrip','lip','belady','opt','ship','mru'] for typ in 'rw'),flush=True)
for p,name in inputs(sys.argv[1]):
 if len(sys.argv)>2 and not any(name.startswith(x) for x in sys.argv[2:]):continue
 for w,b,m in [(1,64,0),(16,64,0),(32,64,0),(16,32,0),(32,32,0),(32,128,0),(1,64,12),(1,64,32),(32,64,32),(32,64,128)]:
  subprocess.run(['./limits',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000'),str(w),str(b),str(m)],check=True)
