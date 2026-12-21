"""Common scoring over the archived real-core logs. Run with Python 3.10+."""
from pathlib import Path
import csv,sys,re,json,io,subprocess,tarfile
here=Path(__file__).resolve().parent
second=here.parent/'second'
sys.path.insert(0,str(second/'quant'))
from analyze import pack,s,decode,correlate,unpack,setup,original,grid
from score import modes,parse
from run import manifest
groups=['old45','new9','eight']
def configure(group):
    rows=manifest(group)
    s.inputs=rows
    s.programs=pack.programs=[r['program'] for r in rows]
    s.cohort={p:group for p in s.programs}
    assert len(set(s.programs))==len(s.programs)
def prepare(group,name):
    configure(group)
    if group=='long':
        rows=s.read(here/name,'native',['native'])
        rows.update(s.read(here/name,'ordinary',['raw','long','joint']))
        return rows
    d=second/{'old45':'core','new9':'validation','eight':'blind'}[group]
    rows=s.read(d,'native',['native'])
    rows.update(s.read(d,'sim',s.p12))
    folder=second/'loop' if group=='old45' else d
    list(grid(folder/'guard.tar.xz',modes,s.programs,rows,{}))
    tag='confirmation' if group=='eight' else group
    for (p,m),body in unpack(second/'exits'/(tag+'.tar.xz'),s.programs,['literalE','quantizedE']):
        rows[p,m]=correlate(rows[p,'native'][1],decode(body,m))
    return rows
def choices(study,g):
    config='probe/modes' if study=='guard' else f'{study}/'+(g if g in ('long','native','ordinary') else 'modes')
    return list(json.loads((here/(config+'.json')).read_text()))
def archive(study,g,path,dest):
    configure(g if g in groups else 'long')
    names=choices(study,g)
    assert f'Finished {len(names)*len(pack.programs)} jobs and 0 failures' in (path/(g+'.log')).read_text()
    pack.archive(path/g,dest/(g+'.tar.xz'),names)
def tagged(text,mode,experiment):
    expected=1 if mode in ('repeat','combined') else 2 if mode=='older' else 0
    if experiment=='window':
        marker=f'WINDOW {expected}\n'.encode()
        assert text.count(marker)==1
        text=text.replace(marker,b'')
        skips=0
    elif experiment=='guard':
        counts=re.findall(b'^GUARD ([0-9]+)\n',text,re.M)
        assert len(counts)==5
        skips=sum(map(int,counts))
        text=re.sub(b'^GUARD [0-9]+\n',b'',text,flags=re.M)
    elif experiment=='first':skips=0
    else:raise ValueError(experiment)
    assert text.count(b'QUANT 0\n')==1
    drops=text.count(b'AUDIT FIFO\n')
    text=text.replace(b'QUANT 0\n',b'').replace(b'AUDIT FIFO\n',b'')
    plain,good,bad=parse(text,'both' if mode=='both' else 'exit',projection=mode in ['literalE','combined'])
    return plain,dict(correct=good,incorrect=bad,drops=drops,skipped=skips)
def columns(experiment,group):
    rows=prepare(group,experiment)
    new=choices(experiment,group)
    events=[]
    if experiment=='guard':
        probes={(r['program'],r['mode']):int(r['late']) for r in csv.DictReader((here/'probe/programs.csv').open()) if r['group']==group}
    for (p,m),body in unpack(here/experiment/(group+'.tar.xz'),s.programs,new):
        clean,extra=tagged(body,m,experiment)
        label=m
        if experiment=='guard':
            label='guard_'+m
            n=probes.pop((p,m))
            if not n:assert clean==rows[p,m][1] and extra['skipped']==0
            else:assert extra['skipped']>0
            extra['native_mismatch']=n
        events.append(dict(group=group,program=p,mode=label,**extra))
        assert (p,label) not in rows
        rows[p,label]=correlate(rows[p,'native'][1],clean)
    s.validate(rows)
    if experiment=='guard':
        assert not probes
        names=['exit','literalE','guard_exit','guard_literalE']
        pairs=[('guard_exit','exit'),('guard_literalE','literalE'),('literalE','exit'),('guard_literalE','guard_exit')]
    else:
        names=['raw','exit','both','literalE','repeat','older','combined','long','joint']
        pairs=[('repeat',k) for k in ['exit','older','literalE','both','raw','combined']]
        pairs.extend([('older','exit'),('combined','literalE'),('combined','exit'),('combined','older'),
                      ('exit','raw'),('both','raw'),('literalE','exit'),('joint','raw'),('long','raw')])
    results=[dict(group=group,program=p,mode=m,**rows[p,m][0]) for p in s.programs for m in names]
    summary=list(s.score(rows,pairs,[group]))
    for r in summary:
        m,base=r['mode'],r['base']
        r['period_margin']=100/(1+r['cycles']/100)-100
        r['summed_cycles']=sum(rows[p,m][0]['cycles']-rows[p,base][0]['cycles'] for p in s.programs)
    return {'events':events,'results':results,'summary':summary}
def main(study,cmd,*args):
    assert __debug__ and study in ('guard','window')
    if cmd=='pack':
        g,src,dst=args
        archive(study,g,Path(src),Path(dst))
        return
    assert cmd in ('verify','create')
    tables={k:[] for k in ('events','results','summary')}
    for g in groups+(['long'] if study=='window' else []):
        for k,values in columns(study,g).items():tables[k].extend(values)
    for k,table in tables.items():
        f=here/study/(k+'.csv')
        buf=io.StringIO()
        w=csv.DictWriter(buf,list(table[0]),lineterminator='\n')
        w.writeheader()
        for r in table:w.writerow({a:round(b,7) if isinstance(b,float) else b for a,b in r.items()})
        if cmd=='create':
            with f.open('x') as file:file.write(buf.getvalue())
        else:assert f.read_bytes()==buf.getvalue().encode(),k
    print(study,len(tables['results']),'comparable observations,',len(tables['events']),'new matched runs,',len(tables['summary']),'contrasts checked')
if __name__=='__main__':main(*sys.argv[1:])
