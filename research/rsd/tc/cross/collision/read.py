"""Compare private and merged 17-bit keys. No finite slot replacement."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,tarfile,subprocess,sys,tempfile
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from probe.score import report
def run(out):
    root=d.parent/'votes'
    ref={(r['program'],r['mode'],int(r['width'])):r for r in csv.DictReader((root/'programs.csv').open())}
    fields=['keys','minority','start0','start1','start2','start3']
    names=['updates']+[scope+'_'+k for scope in ['private','shared'] for k in fields]
    rows=[]
    agg=defaultdict(Counter)
    with tempfile.TemporaryDirectory() as work, tarfile.open(root/'served.tar.xz','r|xz') as archive:
        exe=Path(work)/'share'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',d/'share.cc','-o',exe],check=True)
        for f in archive:
            p,m=f.name[:-4].rsplit('_',1)
            job=subprocess.run([exe,str(int(m=='repeat'))],input=archive.extractfile(f).read(),stdout=subprocess.PIPE,check=True)
            sample={}
            for w,k,*counts in csv.reader(io.StringIO(job.stdout.decode())):
                w=int(w)
                src=ref[p,m,w]
                assert len(counts)==len(names) and int(counts[0])==int(src['updates'])
                t=dict(zip(names,map(int,counts)))
                assert t['shared_minority']>=t['private_minority'] and t['shared_keys']<=t['private_keys']
                equivalent=dict(tag='repeat',row='repeat',placebo='raw',orient='repeat').get(k,k)
                if k!='two' and (k!='orient' or w!=16):
                    for a in fields:assert t['private_'+a]==int(src[equivalent+'_'+a])
                sample[w,k]=t
                a=sample[w,'raw']
                for suffix in fields[1:]:
                    u='private_'+suffix
                    v='shared_'+suffix
                    t['split_'+suffix]=t[u]-a[u]
                    t['net_'+suffix]=t[v]-a[v]
                    t['sharing_'+suffix]=t['net_'+suffix]-t['split_'+suffix]
                for key in ('split','net','sharing'):
                    t[key+'_start0to3']=sum(t[key+'_start'+str(i)] for i in range(4))
                rows.append(dict(program=p,stream=m,width=w,mode=k,**t))
                agg[m,w,k].update(t)
            assert len(sample)==24
            for w in (4,8,16):
                for b in ('repeat','older'):
                    assert sample[w,'two']['private_minority']<=sample[w,b]['private_minority']
                assert sample[w,'orient']['private_minority']<=sample[w,'repeat']['private_minority']
    assert len(rows)==288 and len(agg)==48
    report(rows,out,'programs.csv',d)
    report([dict(stream=m,width=w,mode=k,**v) for (m,w,k),v in sorted(agg.items())],out,'summary.csv',d)
    print('288 private and shared stream comparisons checked')
if __name__=='__main__':run(d if sys.argv[1:]==['--write'] else None)
