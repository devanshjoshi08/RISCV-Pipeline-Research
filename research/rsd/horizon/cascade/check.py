"""Recompute RV ceilings and verify CBP census, optionally decoding the original windows."""
import argparse, csv, gzip, hashlib, io, os, subprocess, tempfile
from pathlib import Path
from collections import Counter,defaultdict

D=Path(__file__).resolve().parent
R=D.parents[1]
if not __debug__:raise SystemExit('enable assertions')
assert hashlib.sha256((D/'PLAN.md').read_bytes()).hexdigest()=='3172e2a66bdf9d040fdef5554ef9c9d6a5c40323586af84de98521bbb0112eb2'


def rows(path):
    with path.open() as f:return list(csv.DictReader(f))


def report(name,data,write):
    out=io.StringIO()
    w=csv.DictWriter(out,list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    if write:(D/name).write_text(out.getvalue())
    assert out.getvalue()==(D/name).read_text(),name


def rv(write):
    groups={'old45':'second/inputs','new9':'second/newapps','eight':'second/finalapps','long':'cross/apps'}
    words={}
    for g,path in groups.items():
        for r in rows(R/'tc'/path/'sites.csv'):
            words[g,r['program'],int(r['pc'])]=int(r['word'],16)
    sites=defaultdict(dict)
    for r in rows(D.parent/'diamond/shapes.csv'):
        g,p,pc=r['group'],r['program'],int(r['pc'])
        b=words.pop((g,p,pc))
        disp=-(b>>31)*4096+((b>>7&1)<<11)+((b>>25&63)<<5)+((b>>8&15)<<1)
        assert b&127==99 and disp==int(r['offset'])
        sites[g,p][pc]=(r,pc+disp,{b>>15&31,b>>20&31}-{0})
    assert not words and len(sites)==68
    out=[]
    for r in rows(D.parent/'diamond/images.csv'):
        g,p,m=r['group'],r['program'],r['mode']
        n=int(r['instructions'])
        z=sites[g,p]
        for kind,dist in [('adjacent',(1,)),('gap',(2,3,4))]:
            used=set()
            pair=bound=unique=late=second=0
            for a,(x,t,s) in z.items():
                for delta in dist:
                    b=a+4*delta
                    if b not in z or not(t<a or t>b+4):continue
                    y,u,h=z[b]
                    if u!=t:continue
                    used.update((a,b))
                    pair+=1
                    nt=int(x['count'])-int(x['taken'])
                    cap=min(nt,int(y['taken']))
                    primary=min(int(x[m]),cap)
                    bound+=primary
                    second+=min(int(y[m]),cap)
                    if s-h:
                        unique+=1
                        late+=primary
            union=sum(int(z[pc][0][m]) for pc in used)
            out.append(dict(group=g,program=p,mode=m,kind=kind,instructions=n,errors=r['errors'],
                            pairs=pair,unique_pairs=unique,union_errors=union,first_cap=bound,
                            unique_cap=late,second_cap=second,above=int(10000*late>=n)))
    report('rv.csv',out,write)
    for mode in ('raw','exit','both'):
        for kind in ('adjacent','gap'):
            t=Counter()
            for r in out:
                if r['mode']==mode and r['kind']==kind:
                    t.update({k:int(v) for k,v in list(r.items())[4:]})
            print(mode,kind,dict(t))


def cbp(paths,write):
    fields='gap status first second unique load prior n'.split()
    evidence=[]
    if paths:
        with tempfile.TemporaryDirectory() as tmp:
            exe=Path(tmp)/'scan'
            subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++17','-Wall','-Wextra','-Werror',
                            D/'cbp.cc','-o',exe],check=True)
            for group,part,location,manifest in zip('ab',['cbp-time','cbp-later'],paths,['windows.csv','inputs.csv']):
                results={r['program']:r for r in rows(R/part/'results.csv') if r['policy']=='0'}
                for w in rows(R/part/manifest):
                    name=w['group']
                    r=results.pop(name)
                    stream=gzip.decompress((location/(name+'.gz')).read_bytes())
                    pred=location.parent/'runs'/(name+'_0')/'predictions.bin'
                    assert hashlib.sha256(stream).hexdigest()==w['record_sha256']
                    assert hashlib.sha256(pred.read_bytes()).hexdigest()==r['predictions_sha256']
                    with tempfile.TemporaryFile(dir=tmp) as fd:
                        fd.write(stream);fd.seek(0)
                        lines=subprocess.check_output([exe,pred],stdin=fd,text=True).splitlines()
                    warm,meas,err=map(int,lines[0].split())
                    assert (warm+meas,meas,err)==tuple(int(r[k]) for k in ('full_conditional','conditional','misses'))
                    for line in lines[1:]:
                        vals=line.split()
                        assert len(vals)==len(fields)
                        evidence.append(dict(group=group,category=name,**dict(zip(fields,vals))))
                assert not results
        report('cbp_counts.csv',evidence,write)
    else:evidence=rows(D/'cbp_counts.csv')
    assert hashlib.sha256((D/'cbp_counts.csv').read_bytes()).hexdigest() == '174bef06b8e33c30eb4f97ea739c1d015feba701d2297faabfb79b3db7e6f440'
    records=rows(R/'tc/review/windows.csv')
    valid={(r['group'],r['category']) for r in records}
    cnt=defaultdict(Counter)
    seen=set()
    for row in evidence:
        g,p=row['group'],row['category']
        gap,status,x,y,u,l,v,n=[int(row[k]) for k in fields]
        assert gap in range(4) and status in (0,1,2) and all(z in (0,1) for z in (x,y,u,l,v)) and l<=u and n>0
        key=g,p,gap,status,x,y,u,l,v
        assert key not in seen and (g,p) in valid
        seen.add(key)
        c=cnt[g,p,'gap' if gap else 'adjacent']
        if status==0:c['different']+=n
        elif status==2:
            c['unknown']+=n
            c['unknown_possible']+=n*x*u
        else:
            c.update(events=n,first=n*x,second=n*y,both=n*x*y,unique=n*u,
                     unique_first=n*x*u,load=n*l,load_first=n*x*l,prior_first=n*x*u*v)
    out=[]
    for row in records:
        g,p=row['group'],row['category']
        for kind in ('adjacent','gap'):
            c=cnt[g,p,kind]
            assert c['different']+c['unknown']+c['events']<=int(row['test_n'])
            fields='different unknown unknown_possible events first second both unique unique_first load load_first prior_first'.split()
            out.append(dict(group=g,category=p,kind=kind,**{k:c[k] for k in fields},above=int(c['unique_first']>=200)))
    report('cbp.csv',out,write)
    for kind in ('adjacent','gap'):
        print(kind,dict(sum((c for (g,p,k),c in cnt.items() if k==kind),Counter())))
    return out


def main():
    a=argparse.ArgumentParser()
    a.add_argument('--windows',nargs=2,type=Path)
    a.add_argument('--write',action='store_true')
    arg=a.parse_args()
    assert not arg.write or arg.windows
    rv(arg.write)
    out=cbp(arg.windows,arg.write)
    rv_pass=sum(int(r['above']) for r in rows(D/'rv.csv') if r['kind']=='adjacent' and r['mode']=='raw')
    stages=[{r['category'] for r in out if r['group']==g and r['kind']=='adjacent' and r['above']} for g in 'ab']
    cbp_pass=len(stages[0]&stages[1])
    print('RV',rv_pass,'CBP',cbp_pass,'KEEP' if rv_pass>=4 and cbp_pass>=2 else 'KILL')


if __name__=='__main__':main()
