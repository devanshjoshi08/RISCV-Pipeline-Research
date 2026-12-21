from pathlib import Path
import subprocess,csv,sys,hashlib,resource,concurrent.futures,os
d=Path(__file__).resolve().parent
rsd=d.parents[1]
programs=['new9','eight','long']
def inputs():
    for group,label in zip(programs,['second/newapps','second/finalapps','cross/apps']):
        for row in csv.DictReader((rsd/'tc'/label/'manifest.csv').open()):
            yield group,row
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    src,*args=[Path(a).resolve() for a in sys.argv[1:]]
    assert len(args)==3
    work=d/'work'
    subprocess.run([sys.executable,'-B',d/'build.py',src,work],check=True)
    def run(pair):
        g,r=pair
        p=r['program']
        folder=args[programs.index(g)]
        for e in ['hex','trace']:
            assert hashlib.sha256((folder/(p+'.'+e)).read_bytes()).hexdigest()==r[e+'_sha256']
        with (work/(p+'.log')).open('wb') as f:
            subprocess.run([work/'observe',folder/(p+'.trace'),'+ROM='+str(folder/(p+'.hex')),'+loop_rule=1','+window=0'],stdout=f,check=True,cwd=work,timeout=250)
        print(p,flush=True)
    with concurrent.futures.ThreadPoolExecutor(2) as t:
        list(t.map(run,sorted(inputs(),key=lambda item:-int(item[1]['instructions']))))
