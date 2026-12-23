"""Reverse the tape direction and test first decision and storage deltas."""
from build import D,S,root,build
from run import getcases,cmd
import csv,sys,subprocess,os,hashlib
from collections import Counter
def getrows(file):
    return list(csv.DictReader((D/file).open()))
def main():
    exe=build(instrument=True,single=True)
    d=exe.parent;dif=d/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',D/'diff.cc','-o',dif],check=True)
    ctl={r['trace']:r for t in ['pilot','transfer']for r in getrows(t+'_64_0_controls.csv')}
    one={r['trace']:r for r in getrows('one_0.csv')if r['mode']=='0'}
    with (D/'reverse.csv').open('w')as f:
        print('trace,trigger,reference_calls,changed_draws,missing,reference_sha,alter_sha,tape_sha,n,base,alter,diff,provider_diff,sum_diff,tage_diff,random_diff,high_diff,first,last,random_first,direct,'+','.join(f'd{i},n{i}'for i in range(6)),file=f,flush=True)
        for name,p,skip in getcases():
            if name not in one:continue
            path=d/(name+'.rev.in');tape=d/(name+'.rev.choices')
            subprocess.run([exe,'convert',p,path],check=True)
            pos=skip+100000
            def trial(m,k):
                dest=d/f'{name}.rev.{m}.{k}'
                result=subprocess.check_output(list(map(str,[exe,'run',path,dest,64,m,0,pos,k,skip])),env=dict(os.environ,STABILITY_TAPE=str(tape)),text=True).strip().splitlines()[-1]
                return dest,list(map(int,result.split(',')))
            ref,a=trial(2,5) # treatment first
            chk,b=trial(3,0)
            t=one[name]
            assert a[:3]==[int(ctl[name]['conditions']),int(ctl[name]['misses'])+int(t['alter'])-int(t['base']),int(t['fired'])]
            assert a[3]==a[-1]==int(t['calls'])
            raw=cmd(dif,'pair',ref,chk,t['fired'])
            assert int(raw.split(',')[1])==int(t['alter'])
            sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
            print(name,a[2],a[3],b[5],b[6],sha(ref),sha(chk),sha(tape),raw,sep=',',file=f,flush=True)
            for x in [ref,chk,tape,path]:x.unlink()
    v=getrows('reverse.csv')
    print(len(v),[(k,sum(int(r[k])for r in v))for k in ['changed_draws','missing','diff','provider_diff','sum_diff','tage_diff','direct']])
if __name__=='__main__':main()
