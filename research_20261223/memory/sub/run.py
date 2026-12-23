from pathlib import Path
import importlib.util,csv,subprocess,sys,hashlib
here=Path(__file__).resolve().parent
root=here.parents[1]
def load(name):
   p=here.parent/(name+'.py')
   spec=importlib.util.spec_from_file_location(name,p)
   m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def traces():
   for name,source in [('Graph',root/'inputs/Graph_prefix.csv'),('frontier_ai',root/'frontier/ai/first.csv')]:
      for r in csv.DictReader(source.open()):
          p=root/'scratch/traces'/name/r['path']
          assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
          yield (p,'graph' if name=='Graph' else 'ai',r['name'])
   for e in load('v2').files('spec26_prefix.csv',True):
      name,p=e.split('=');yield(Path(p),'spec',name)
   for e in load('run').traces(['first'],check=True):
      name,p=e.split('=');yield(Path(p),'cbp',name)
def launch(binary,n,warm,filters):
   for p,suite,name in traces():
      if not filters or any(x in suite+':'+name for x in filters):
         subprocess.run([here.parent/'.build'/binary,p,suite+','+name,n,warm],check=True)
if __name__=='__main__':
   print('suite,name,rob,lq,cap,loads,stores,misses,peak,maxany,total,over,excess,fitWord,fitByte,single',flush=True)
   launch('window',sys.argv[1],sys.argv[2],sys.argv[3:])
