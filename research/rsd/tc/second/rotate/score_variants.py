"""Shared scoring for the exposed tag and input sensitivity experiments."""
import csv,importlib.util,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'loop'))
from score import s,modes,grid,unpack
spec=importlib.util.spec_from_file_location('packer',root/'core/archive.py')
pack=importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)
loop=['both','bothJ']
def setup(group):
    d={'old45':'inputs','new9':'newapps','data':'perturb'}[group]
    s.inputs=list(csv.DictReader((root/d/'manifest.csv').open()))
    s.programs=pack.programs=[r['program'] for r in s.inputs]
    s.cohort={p:group if group!='data' else p[5:].rstrip('1234') for p in s.programs}
    assert len(set(s.programs))==len(s.programs)=={'old45':45,'new9':9,'data':13}[group]
def original(group):
    d=root/('core' if group=='old45' else 'validation')
    data=s.read(d,'native',['native'])
    data.update(s.read(d,'sim',s.p12))
    d=root/'loop' if group=='old45' else d
    list(grid(d/'guard.tar.xz',modes,s.programs,data,{}))
    s.validate(data)
    return data
def run(group,task):
    setup(group)
    changing=group=='data'
    path=root/'perturb' if changing else here
    fmt='' if changing else group+'_'
    normal=['raw','joint'] if changing else list(s.p12)
    if task=='pack':
        src,dest=map(Path,sys.argv[3:5])
        for tag,arms in [('grid',normal),('guard',loop)]:
            pack.archive(src/(fmt+tag),dest/(fmt+tag+'.tar.xz'),arms)
        if group=='new9':
            pack.programs=['cobs_raw','cobs_joint']
            pack.archive(src,dest/'rotation.tar.xz',list(map(str,range(9))),'cobs_*.log')
        return
    rotation=None if changing else 1
    data=s.read(path,fmt+'grid',normal,rotation=rotation)
    if changing:
        for p in s.programs:data[p,'native']=data[p,'raw']
        truth={r['program']:int(r['taken']) for r in csv.DictReader((root/'perturb/unicorn.csv').open())}
        assert all(truth[p]==sum(a[1] for a in data[p,'raw'][2].values()) for p in s.programs)
        bypc={p:{} for p in s.programs}
        for r in csv.DictReader((path/'sites.csv').open()):
            bypc[r['program']][int(r['pc'])]=int(r['count']),int(r['taken'])
        assert all(bypc[p]=={k:v[:2] for k,v in data[p,'raw'][2].items()} for p in s.programs)
    else:
        control=original(group)
        for p in s.programs:
            for arm in normal+loop:data[p,arm+'0']=control[p,arm]
            assert {k:v[:2] for k,v in data[p,'raw'][2].items()}=={k:v[:2] for k,v in control[p,'native'][2].items()}
            data[p,'native']=data[p,'raw']
    list(grid(path/(fmt+'guard.tar.xz'),loop,s.programs,data,{},rotation=rotation))
    pairs=[('joint','raw'),('bothJ','both'),('joint','both'),('bothJ','raw')]
    if changing:
        setup('new9')
        control=original('new9')
        setup(group)
        for arm in normal+loop:assert data['cobs_control',arm]==control['cobs',arm]
    else:
        pairs.extend([('long','raw'),('projection','raw')]+[(arm,arm+'0') for arm in normal+loop])
    s.validate(data)
    if task=='sites':
        if changing:
            s.emit(dict(program=p,mode=m,byte_test=data[p,m][2][6284][2],limit_test=data[p,m][2][6364][2],
                        taken_limit=data[p,m][2][6364][1],decode_copy=data[p,m][2][6648][2]) for p in s.programs for m in normal+loop)
        else:
            assert group=='new9'
            out=[]
            for (arm,k),body in unpack(path/'rotation.tar.xz',['cobs_raw','cobs_joint'],[str(i) for i in range(9)]):
                m=arm[5:]
                if k in ['0','1']:
                    assert body.split(b'TC_CHECK ')[1]==(control if k=='0' else data)['cobs',m][1].split(b'TC_CHECK ')[1]
                assert ('ROTATION '+k+'\n').encode() in body
                flags=[int(l[-1:]) for l in body.splitlines() if l.startswith((b'TC_SHORT ',b'TC_LOCAL ',b'TC_HISTORY '))]
                assert tuple(flags)==s.p12[m]
                from score import correlate
                res,_,sites=correlate(control['cobs','raw'][1],b'TC_CHECK '+body.split(b'TC_CHECK ')[1])
                assert {k:v[:2] for k,v in sites.items()}=={k:v[:2] for k,v in control['cobs','raw'][2].items()}
                out.append(dict(rotation=k,mode=m,cycles=res['cycles'],errors=res['errors'],byte_test=sites[6284][2],limit_test=sites[6364][2]))
            s.emit(out)
    else:
        s.report(data,normal+loop,pairs,task,['perm','redistribute','text'] if changing else [group])
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
