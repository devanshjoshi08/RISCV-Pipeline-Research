from run import *
print('name,n,width,kb,'+','.join(f'{k}_{typ}' for k in ['lru','srrip','brrip','lip','belady','opt','ship','mru'] for typ in 'rw'),flush=True)
for p,name in inputs(sys.argv[1]):
 for w in sys.argv[2:] or ['1']:
  subprocess.run(['./limits',p,name,os.getenv('N','1500000'),os.getenv('WARM','100000'),w],check=True)
