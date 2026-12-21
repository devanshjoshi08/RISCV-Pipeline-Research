"""Validate exact cover, passive replay and loop override attribution on SoomRV."""
from pathlib import Path
import csv,io,tarfile,re,sys,importlib.util
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('core_score',here.parent/'core/score.py')
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
modes=[m+suffix for m in ['base','exit','both'] for suffix in ('','J')]
pairs=[('base','raw'),('baseJ','joint'),('exit','raw'),('both','raw'),('exit','base'),('both','base'),
       ('both','exit'),('joint','both'),('joint','exit'),('baseJ','base'),('exitJ','exit'),('bothJ','both'),
       ('exitJ','joint'),('bothJ','joint'),('bothJ','exitJ')]
def parse(text,m,projection=False):
    rule=['base','exit','both'].index(m.rstrip('J'))
    j=int(m.endswith('J'))
    for h in [f'TRIP {rule}', f'TC_HISTORY W=64 K=56 P=12 enabled={j}', f'TC_LOCAL cap=63 enabled={int(projection)}',
              f'TC_SHORT W=32 K=24 P=12 enabled={int(j or projection)}']:
        line,text=text.split(b'\n',1)
        assert line.decode()==h,(m,line,h)
    pre,post=text.split(b'TC_CHECK ')
    improve=regress=0
    for line in pre.splitlines():
        g=re.fullmatch(rb'OVERRIDE ([a-f\d]{8}) ([01]) ([01]) ([01])',line)
        assert rule and g,(m,line)
        addr,prev,new,act=g.groups()
        assert prev!=new and 0<int(addr,16)<32768
        improve+=new==act
        regress+=prev==act
    return b'TC_CHECK '+post,improve,regress
def correlate(raw,t):
    assert t.count(b'OBS cycles=')==t.count(b' done=1\n')==1
    assert raw.splitlines()[0].startswith(b'TC_CHECK ')
    obs={k:int(n) for k,n in (s.split('=') for s in t.decode().splitlines()[-1].split()[1:])}
    assert list(obs)==s.fields and 0<obs['first']<=obs['cycles']
    assert t.startswith(('TC_CHECK retired={retired} cond={cond} errors={errors} done=1\n'.format(**obs)).encode())
    control={k:int(n) for k,n in (s.split('=') for s in raw.decode().splitlines()[-1].split()[1:])}
    assert all(obs[k]==control[k] for k in ('retired','count','cond'))
    sites={}
    for line in t.decode().splitlines()[1:-1]:
        kind,*ns=line.split()
        pc,n,a,e,b=map(int,ns)
        assert kind=='SITE' and pc not in sites and 0<=a<=n and 0<=b<=a and 0<=e<=n-b
        sites[pc]=(n,a,e,b)
    for k,i in [('cond',0),('errors',2),('targets',3)]:
        assert obs[k]==sum(v[i] for v in sites.values())
    return obs,t,sites
def unpack(src,programs,ms):
    names={p+'_'+m+'.log':(p,m) for p in programs for m in ms}
    with tarfile.open(src,'r|xz') as ar:
        for f in ar:
            assert f.isfile() and f.size<80000000
            yield names.pop(f.name),ar.extractfile(f).read()
    assert not names
def grid(source,mode_list,programs,data,extras,audit=None,rotation=None):
    for (p,m),text in unpack(source,programs,mode_list):
        if rotation is not None:
            marker=f'ROTATION {rotation}\n'.encode()
            assert text.count(marker)==1
            text=text.replace(marker,b'')
        boundary=busy=drops=flushed=0
        if audit:
            keep=[]
            for line in text.splitlines(keepends=True):
                if line==b'AUDIT FIFO\n':drops+=1
                elif line==b'AUDIT BOUNDARY 0\n':boundary+=1
                elif line==b'AUDIT BOUNDARY 1\n':busy+=1
                elif line==b'AUDIT FLUSH\n':flushed+=1
                else:keep.append(line)
            assert b''.join(keep)==audit[p,m]
        else:
            extras[p,m]=text
        if audit:
            text=b''.join(keep)
        else:
            drops=text.count(b'AUDIT FIFO\n')
            text=text.replace(b'AUDIT FIFO\n',b'')
        clean,good,bad=parse(text,m)
        obs,t,sites=correlate(data[p,'native'][1],clean)
        data[p,m]=(obs,t,sites)
        yield dict(program=p,mode=m,corrected=good,introduced=bad,cover=sites[5860][2] if p=='cover' else '',
                   duff=sites[6164][2] if p=='duff' else '',gsm=sites[7348][2] if p=='gsm_dec' else '',
                   **(dict(drops=drops,boundary=boundary,same_cycle=busy,flushed=flushed) if audit else dict(drops=drops) if source.name=="guard.tar.xz" else {}))
if __name__=='__main__':
    data=s.read(here.parent/'core','native',['native'])
    data.update(s.read(here.parent/'core','sim',s.p12))
    logs={}
    kind='guard' if '--guard' in sys.argv else 'trips'
    points=list(grid(here/(kind+'.tar.xz'),modes,s.programs,data,logs))
    s.validate(data)
    if sys.argv[1]=='changes':
        before={(p,m):data[p,m][0] for p in s.programs for m in modes}
        assert kind=='trips'
        after=list(grid(here/'guard.tar.xz',modes,s.programs,data,{}))
        s.validate(data)
        s.emit(dict(program=p,mode=m,delta_cycles=data[p,m][0]['cycles']-v['cycles'],
                    delta_errors=data[p,m][0]['errors']-v['errors']) for (p,m),v in before.items())
    elif sys.argv[1]=='counts':s.emit(points)
    elif sys.argv[1]=='audit':s.emit(grid(here/'audit.tar.xz',modes,s.programs,data,{},logs))
    else:s.report(data,modes,pairs,sys.argv[1])
