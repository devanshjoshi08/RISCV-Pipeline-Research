"""Test the narrow same-block return rule on unmodified packet metadata."""
import collections, csv, os
from probe import WORK, B, CFG, HITIP, BASE, build, trace, digest, run

def analyze(log,lag,off):
    events=collections.defaultdict(dict)
    packets=collections.defaultdict(list)
    for pos,line in enumerate(log.splitlines()):
        if not line.startswith('EV '):continue
        _,what,j,t,ip,ea=line.split()
        j,t,ip,ea=map(int,(j,t,ip,ea))
        if what=='p':
            packets[ea].append(t)
            continue
        assert what not in events[j]
        events[j][what]=(t,pos,ip,ea)
    width=4+lag
    modes=collections.Counter()
    for it in range(384,640):
        aid=it*width
        a=events[aid]
        b=events[aid+1+lag]
        c=events[aid+2+lag]
        nxt=events[aid+width]
        assert set(a)==set(b)==set('xqsrdh'),(lag,off,it,a,b)
        va=BASE+128*(it%8)
        for e,k,ea in [(a,0,va+off),(b,1+lag,va)]:
            assert all(v[2]==HITIP+4*k for v in e.values())
            assert all(e[w][3]==ea for w in 'qsh')
            assert e['q'][0]==e['s'][0]==e['h'][0]-2
            assert e['h'][0]+1 in packets[ea]
        assert a['q'][0]+lag==b['q'][0]
        assert a['r'][3]==va+off and a['h'][0]+1==a['r'][0]
        assert b['r'][3] in {va,va+off}
        assert b['r'][0]==(b['h'][0]+1 if b['r'][3]==va and off else a['r'][0] if off else b['r'][0])
        assert c['x'][0]==b['d'][0]==b['r'][0]+1
        q=b['q'][0]
        modes[(b['s'][0]-q,b['h'][0]-q,b['r'][0]-q,b['d'][0]-q,c['x'][0]-q,
               int(c['x'][1]<b['h'][1]),b['r'][3]-va,nxt['q'][0]-a['q'][0])]+=1
    assert len(modes)==1,modes
    return next(iter(modes))

def main():
    WORK.mkdir(parents=True,exist_ok=True)
    if not os.environ.get('SKIP_BUILD'):build()
    with open(WORK/'results.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('lag offset exact instr cycles b_start b_hit b_delivery b_done c_issue c_before_hit_event packet_offset iteration_cycles trace_sha'.split())
        for lag in (1,2,3,4):
            for off in (0,8,16,32,56,64):
                path=trace(lag,off)
                base,_=run(B/CFG,path,lag,False)
                for exact in (0,1):
                    result,log=run(WORK/'probe',path,lag,exact)
                    if not exact:assert result==base
                    metrics=analyze(log,lag,off)
                    out.writerow([lag,off,exact,*result,*metrics,digest(path)])
                    f.flush()
                    if lag==2 and off==32 and not exact:
                        data=[]
                        for line in log.splitlines():
                            if not line.startswith('EV '):continue
                            _,ev,j,t,ip,ea=line.split()
                            if 2601<=int(t)<=2609 and (ev=='p' or 2604<=int(j)<=2608):data.append(line)
                        (WORK/'witness.log').write_text('\n'.join(data)+'\n')
if __name__=='__main__':main()
