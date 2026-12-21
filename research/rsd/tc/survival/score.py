"""Check two exact captures per case. Replay single-cycle decisions offline."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,io,json,sys,tarfile,subprocess,tempfile,re
from readlogs import logs,here,names
import selection
cross=here.parent/'cross'
sys.path.insert(0,str(cross))
from probe.score import report
fields={
    'episodes':'unblocked first first_wrong first_save first_harm later_save later_harm beneficial adverse oracle maximum',
    'requests':'updates regular wrong loop disagree',
    'bank':'alloc replaced unused no_save resident live_unused wins implicit active unique better worse same first_same',
    'directory':'matches same same_wrong wrong save harm blocked flips eligible_wrong eligible_save eligible_harm'
}
def subset(files):
    wanted=set(names())
    controls={}
    for f in files:
        with tarfile.open(cross/f,'r|xz') as tar:
            for i in tar:
                if i.name in wanted:
                    assert i.name not in controls
                    controls[i.name]=tar.extractfile(i).read()
    return controls
def main(out):
    assert __debug__
    controls=subset(['window/long.tar.xz','route/long.tar.xz'])
    served=subset(['votes/served.tar.xz'])
    assert len(controls)==30 and len(served)==12
    modes=json.loads((here/'modes.json').read_text())
    assert list(modes)==['exit','repeat','older','tag','row']
    tables=defaultdict(list)
    totals=defaultdict(Counter)
    sums=Counter()
    assert sorted(p.name for p in (here/'select').glob('*.xz'))==sorted(n+'.xz' for n in names())
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        binary=d/'score'
        subprocess.run(['c++','-std=c++17','-Wall','-Wextra','-Werror','-O3',here/'score.cc','-o',binary],check=True)
        for name,raw in logs():
            program,mode=name[:-4].rsplit('_',1)
            second=selection.decode(raw,(here/'select'/(name+'.xz')).read_bytes())
            assert raw.count(b'\nY ')==0
            assert modes[mode]==['+loop_rule=1','+window='+str(list(modes).index(mode))]
            clean=d/'control'
            old=d/'prior'
            command=[binary,str(list(modes).index(mode)),clean,old]
            r=subprocess.run(command,input=second,stdout=subprocess.PIPE,check=True)
            ref=controls.pop(name)
            assert clean.read_bytes()==ref
            if mode in ('exit','repeat'):assert old.read_bytes()==served.pop(name)
            obs,=re.findall(b'^OBS (.*)$',ref,re.M)
            obs={k.decode():int(v) for k,v in re.findall(rb'(\w+)=(\d+)',obs)}
            sums.update(jobs=2,cycles=2*obs['cycles'],retired=2*obs['retired'],conditional=2*obs['cond'])
            seen=[]
            worst={}
            for key,level,*values in csv.reader(io.StringIO(r.stdout.decode())):
                assert len(values)==len(fields[key].split())
                metrics=dict(zip(fields[key].split(),map(int,values)))
                if key=='requests':
                    assert 0<=obs['cond']-metrics['updates']<=1
                    assert metrics['loop']==second.count(b'\nY ')
                    assert metrics['disagree']==ref.count(b'OVERRIDE ')
                if key=='episodes':
                    assert metrics['first']<=metrics['unblocked']
                    metrics['first_added']=metrics['first_harm']-metrics['first_save']
                    metrics['later_added']=metrics['later_harm']-metrics['later_save']
                    worst[level]=metrics
                if key=='directory':
                    q=worst[level]
                    assert q['unblocked']==metrics['matches']-metrics['blocked']
                    assert q['first_harm']+q['later_harm']==metrics['eligible_harm']
                    assert q['first_save']+q['later_save']==metrics['eligible_save']
                    metrics['added']=metrics['harm']-metrics['save']
                    metrics['eligible_added']=metrics['eligible_harm']-metrics['eligible_save']
                tables[key].append(dict(program=program,mode=mode,level=level,**metrics))
                bucket=totals[key,mode,level]
                previous_max=bucket['maximum']
                bucket.update(metrics)
                if key=='episodes':bucket['maximum']=max(previous_max,metrics['maximum'])
                seen.append((key,level))
            assert seen==[('requests','all')]+[('bank',k) for k in ['4','8','16']]+[(j,k) for k in ['row','all','slot'] for j in ['episodes','directory']]
    assert not controls and not served and sums['jobs']==60
    for key in tables:
        report(tables[key],out,key+'.csv',here)
        report([dict(mode=m,level=l,**t) for (k,m,l),t in totals.items() if k==key],out,key+'_totals.csv',here)
    report([dict(sums)],out,'ledger.csv',here)
    print('Two exact replays of 30 controls, 12 earlier service streams and all selection marks validated',dict(sums))
if __name__=='__main__':main(here if sys.argv[1:]==['--write'] else None)
