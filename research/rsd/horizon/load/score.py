from pathlib import Path
import io,csv,tarfile,sys,re,hashlib,tempfile,subprocess
from collections import Counter,defaultdict
d=Path(__file__).resolve().parent
tc=d.parents[1]/'tc'
sys.path.insert(0,str(tc/'cross'))
from run import manifest
from probe.score import report
sources={'old45':'second/loop/guard','new9':'second/validation/guard','eight':'second/blind/guard','long':'cross/window/long'}
cols='instructions conditional errors eligible eligible_errors both stale other_before other_later_errors hits saved spoiled changed other_changed rejected aliases trained dropped pending available available_saved available_harm'.split()
modes='address operand stable full direct128 lag64 direct128lag64 pc value valueLag value128 value128lag64 valueSameKey valueUnsafe'.split()
def reference(g):
    p=tc/(sources[g]+'.tar.xz')
    data={}
    with tarfile.open(p,'r|xz') as t:
        for f in t:
            if f.name.endswith('_exit.log'):data[f.name[:-9]]=t.extractfile(f).read()
    return data
def pack(folder):
    with tarfile.open(d/'captures.tar.xz','x:xz',preset=3) as t:
        for g in sources:
            for m in manifest(g):
                p=m['program'];name=p+'.log'
                buf=(folder/name).read_bytes()
                assert buf.count(b'OBS cycles=')==buf.count(b' done=1\n')==1
                o=tarfile.TarInfo(name);o.size=len(buf)
                t.addfile(o,io.BytesIO(buf))
def audit(log,raw,g,meta):
    data=re.sub(rb'^MISS .*\n',b'',log,flags=re.M)
    assert data.count(b'WINDOW 0\nQUANT 0\n')==1
    if g!='long':data=data.replace(b'WINDOW 0\nQUANT 0\n',b'')
    assert data==raw,meta['program']
    misses=[tuple(map(int,r)) for r in re.findall(rb'^MISS (\d+) (\d+) (\d+)$',log,re.M)]
    obs,=re.findall(b'^OBS (.*)$',log,re.M)
    val={k.decode():int(v) for k,v in re.findall(rb'(\w+)=(\d+)',obs)}
    assert len(misses)==val['errors'] and val['retired']==int(meta['instructions'])
    assert all(x[0]<y[0] and x[2]<=y[2] for x,y in zip(misses,misses[1:]))
    assert all(i<val['retired'] and val['first']<=tick<=val['cycles'] for i,pc,tick in misses)
    counts=Counter(pc for i,pc,tick in misses)
    assert sum(counts.values())==sum(int(a) for a in re.findall(rb'^SITE \d+ \d+ \d+ (\d+) \d+$',log,re.M))
    for pc,a in re.findall(rb'^SITE (\d+) \d+ \d+ (\d+) \d+$',log,re.M):
        assert counts.pop(int(pc),0)==int(a)
    assert not counts
    return val,misses
def main(args):
    write=args[:1]==['--write']
    paths=list(map(Path,args[int(write):]))
    actual={};rows=[];totals=defaultdict(Counter)
    assert not write or len(paths)==4
    if not paths:
        with (d/'programs.csv').open() as f:
            for r in csv.DictReader(f):
                k=(r['program'],r['mode'])
                assert k not in actual
                actual[k]=[int(r[a]) for a in cols]
    with tempfile.TemporaryDirectory() as scratch,tarfile.open(d/'captures.tar.xz','r|xz') as t:
        temp=Path(scratch)
        exe=temp/'model'
        if paths:subprocess.run(['c++','-O3','-std=c++17','-Werror','-Wall','-Wextra',d/'reuse.cc','-o',exe],check=True)
        logs={f.name:t.extractfile(f).read() for f in t}
        assert len(logs)==len(t.getnames())==68
        for ix,g in enumerate(sources):
            ref=reference(g)
            for meta in manifest(g):
                p=meta['program']
                val,miss=audit(logs.pop(p+'.log'),ref.pop(p),g,meta)
                if paths:
                    blob=(paths[ix]/(p+'.trace')).read_bytes()
                    assert hashlib.sha256(blob).hexdigest()==meta['trace_sha256']
                    mfile=temp/'miss'
                    mfile.write_text(''.join('%d %d\n'%(a,b) for a,b,tick in miss))
                    task=subprocess.run([exe,mfile],input=blob,capture_output=True)
                    assert task.returncode==0,(p,task.stderr)
                    for m,*nums in csv.reader(io.StringIO(task.stdout.decode())):
                        assert (p,m) not in actual
                        actual[p,m]=list(map(int,nums))
                prev=None
                for name in modes:
                    z=actual.pop((p,name))
                    assert len(z)==len(cols)
                    a=dict(zip(cols,z))
                    assert (val['retired'],val['cond'],val['errors'])==tuple(z[:3])
                    assert prev is None or prev==z[:9]
                    prev=z[:9]
                    assert a['trained']+a['dropped']+a['pending']==a['eligible']
                    assert a['saved']<=a['eligible_errors']<=a['errors']
                    assert a['saved']+a['spoiled']<=a['hits']<=a['eligible']<=a['conditional']
                    if name in ['full','direct128','lag64','direct128lag64','valueSameKey']:assert a['other_changed']==0
                    if name not in modes[:3]+['pc','valueUnsafe']:assert a['spoiled']==a['changed']==0
                    net=a['saved']-a['spoiled']
                    a['net']=net;a['threshold']=int(net*10000>=a['instructions'])
                    rows.append(dict(group=g,program=p,mode=name,**a))
                    for tag in (g,'total'):totals[tag,name].update(a)
            assert not ref
        assert not actual and not logs
    by={(r['program'],r['mode']):r for r in rows}
    for tab in csv.DictReader((d/'initial/programs.csv').open()):
        r=by[tab['program'],tab['mode']]
        assert all(str(r[k])==v for k,v in tab.items())
    for r in rows:
        assert 0<=r['available_saved']<=r['saved']
        assert 0<=r['available_harm']<=r['spoiled']
        assert r['available_saved']+r['available_harm']<=r['available']<=r['hits']
        if r['mode'] in ('full','lag64'):
            c=by[r['program'],'value' if r['mode']=='full' else 'valueLag']
            assert c['hits']>=r['hits'] and c['saved']>=r['saved']
        if r['mode']=='valueSameKey':
            assert all(r[k]==by[r['program'],'direct128lag64'][k] for k in cols)
    sums=[]
    for (g,m),a in totals.items():
        batch=[r for r in rows if r['mode']==m and (r['group']==g or g=='total')]
        best=max(batch,key=lambda r:r['net'])
        sums.append(dict(group=g,mode=m,**a,largest=best['program'],largest_net=best['net'],net_without_largest=a['net']-best['net']))
    report(rows,d if write else None,'programs.csv',d)
    report(sums,d if write else None,'summary.csv',d)
    print('All 68 full logs, miss counts,',len(rows),'reuse cases checked', 'with traces' if paths else 'from archive')
if __name__=='__main__':
    if sys.argv[1:2]==['pack']:pack(Path(sys.argv[2]))
    else:main(sys.argv[1:])
