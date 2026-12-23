import csv,subprocess,sys,os,lzma,gzip,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parent
W=R/'scratch/congruence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inputs():
    for g,file,where in [('spec','spec17_prefix','spec17'),('graph','Graph_prefix','Graph'),('server','server_prefix','server'),('gtrace','gtrace_v2_prefix','gtrace_v2')]:
        for r in csv.DictReader((R/'inputs'/(file+'.csv')).open()):
            spec=g=='spec'
            name=r['file'].split('.champsimtrace')[0]if spec else r['name']
            src=R/'scratch/traces'/where/(r['subset']+'/'+r['program']+'.xz'if spec else r['path'])
            yield (r['subset']if spec else g),name,src,r['sha256']
def launch(tag):
    W.mkdir(exist_ok=True,parents=True)
    exe=W/'clauses'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-Wall','-Wextra','-std=c++20',D/'clauses.cc','-o',exe],check=True)
    count=1000000
    with (D/(tag+'.csv')).open('w')as table,(D/(tag+'_sets.csv')).open('w')as sets:
        print('suite,name,n,sha256,'+','.join(k+'_'+m for k in ['ea','flag']for m in ['tested','change','local','deep1','deep2','deep3','deep4']),file=table)
        print('suite,name,sink,depth,count,earlier,later,pc,links',file=sets)
        for g,n,f,exp in inputs():
            pilot=(g=='spec'and n[:3]in ('600','602','605','620','625'))or(g=='graph' and ('Triangle'in n or 'triangle_count'in n)) or (g,n)in (('gtrace','tango'),('server','merced'))
            if pilot!=(tag=='pilot'):continue
            if tag!='pilot'and g in ('gtrace','server'):continue
            assert sha(f)==exp
            with (lzma.open if '.xz'in f.suffix else gzip.open)(f,'rb')as src:b=src.read(count*64)
            assert len(b)==count*64
            q=subprocess.run([exe,str(count)],input=b,capture_output=True)
            if q.returncode:raise RuntimeError((n,q.stderr[:600]))
            stats=q.stderr.decode().strip()
            assert len(stats.split(','))==14
            print(g,n,count,exp,stats,sep=',',file=table,flush=True)
            for row in q.stdout.decode().splitlines():print(g,n,row.rstrip(),sep=',',file=sets)
            sets.flush();print(g,n,stats,flush=True)
if __name__=='__main__':launch(sys.argv[1]if len(sys.argv)>1 else 'pilot')
