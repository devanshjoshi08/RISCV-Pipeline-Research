"""Extract and check the first changed direction in each pair of Rectpack replays."""
from pathlib import Path
import csv,tarfile,re,sys
here=Path(__file__).resolve().parent
def load_logs(name):
    with tarfile.open(here/(name+'.tar.xz')) as a:
        return {f.name:a.extractfile(f).read() for f in a if f.name.startswith('rectpack')}
def fields(r):
    keys=('tick value tag useful write train train_pc train_row train_tag provider taken '
          'alloc3 read read_pc read_row read_tag read191 match3 pred3 selected vote alt').split()
    assert len(r)==len(keys)
    return dict(zip(keys,r))
def compare(mode,a,b,request):
    def first(key):
        return next(x['tick'] for x,y in zip(a,b) if x[key]!=y[key])
    t=int(request['cycle'])
    start=int(request['start'])
    assert len(a)==len(b)==10025
    assert [e['tick'] for e in a]==[e['tick'] for e in b]==list(range(t-24,t+10001))
    at=lambda e:e-t+24
    aa,bb=({x['tick']:x for x in stream} for stream in (a,b))
    # Pre-edge view of row 191. Allocate the replacement on the second edge after lookup.
    assert start==t-22 and aa[start]['read_pc']==2960 and aa[start]['read191']
    assert aa[start]['read_tag']==aa[start]['tag']==419
    assert aa[start+1]['selected']==3
    r=aa[start+2]
    assert (r['train_pc'],r['train_tag'],r['write'],r['alloc3'],r['taken'])==(3306,185,1,1,0)
    assert aa[t]['value']==1 and aa[t]['tag']==185
    assert (aa[t]['train_pc'],aa[t]['train_tag'],aa[t]['taken'],aa[t]['provider'])==(2960,419,0,3)
    assert a[:at(t)]==b[:at(t)]
    assert first('write')==t and aa[t]['write'] and not bb[t]['write']
    assert first('value')==t+2 and (aa[t+2]['value'],bb[t+2]['value'])==(0,1)
    follow=t+88
    assert [i for i in range(t+1,follow+1) if aa[i]['write'] or bb[i]['write']]==[follow]
    for rows in [aa,bb]:
        assert rows[follow]['write'] and rows[follow]['taken'] and not rows[follow]['alloc3']
        assert rows[follow]['train_pc']==3306 and rows[follow]['train_tag']==185
    assert (aa[follow+2]['value'],bb[follow+2]['value'])==(1,2)
    # First changed bank bit is a miss. A later lookup actually selects this bank.
    changed=first('pred3')
    assert not aa[changed]['match3'] and not bb[changed]['match3']
    vote=first('vote')
    assert first('selected')>=vote
    assert all(x['tag']==185 for rows in [a,b] for x in rows[at(t):at(vote)+1])
    for rows in (aa,bb):
        assert rows[vote-1]['read_pc']==3306 and rows[vote-1]['read191'] and rows[vote-1]['read_tag']==185
        assert rows[vote]['match3'] and rows[vote]['selected']==3
    assert (aa[vote]['vote'],bb[vote]['vote'])==(0,1)
    return dict(mode=mode,lookup=start,replacement=start+2,stale=t,first_state=t+2,increment=follow,
                first_changed_bit=changed,first_changed_prediction=vote,delay=vote-t)
if __name__=='__main__':
    original=load_logs('first')
    replay=load_logs('replay')
    assert len(replay)==4
    marks={r['mode']:r for r in csv.DictReader((here.parent/'probe/first.csv').open()) if r['program']=='rectpack'}
    out=[]
    for m in ('exit','literalE'):
        streams=[]
        for bit in [0,3]:
            k=f'rectpack_{m}_{bit}.log'
            assert re.sub(rb'^TRACK .*\n',b'',replay[k],flags=re.M)==original[k]
            streams.append([fields(list(map(int,l.split()[1:]))) for l in replay[k].splitlines() if l.startswith(b'TRACK ')])
        out.append(compare(m,*streams,marks[m]))
    w=csv.DictWriter(sys.stdout,list(out[0]),lineterminator='\n')
    w.writeheader();w.writerows(out)
