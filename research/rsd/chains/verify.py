"""Reconstruct the study tables offline or regenerate event records from fresh simulator output."""
import csv,sys,lzma,hashlib,json,io,re,subprocess,tempfile,itertools
from pathlib import Path
from collections import Counter,defaultdict
d=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Enable assertions')
files={'rf':'frontier/rf.cc','events':'frontier/census.cc','loads':'loads/input.cc','path':'leverage/path.cc','token':'credit/token.cc'}
names='terminal oldest longest plain merge quant oracle'.split()
groups='int fp media compress infra web'.split()
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(lzma.decompress(p.read_bytes()))
def compile_all(work):
    for f,src in files.items():
        subprocess.run(['c++','-std=c++17','-Wall','-Wextra','-Werror','-O3',d/src,'-o',work/f],check=True)
def generate(work,path,flags):
    rows={}
    for k in flags:
        for g in groups:
            key=k+'_'+g
            loc=path/key
            file=loc/'timing.bin'
            data=dict(log=(loc/'sim.log').read_text(),sha=digest(file.read_bytes()))
            for kind in files:
                with file.open('rb') as stream:
                    r=subprocess.run([work/kind],stdin=stream,capture_output=True,check=True,text=True)
                data[kind]=r.stdout
                if kind=='events':data['measured']=list(map(int,r.stderr.split()))
            rows[key]=data
            print('Decoded',key,flush=True)
    return rows
def vals(lines):
    for line in lines.splitlines():yield list(map(int,line.split(',')))
def report(p,rows,write):
    s=io.StringIO()
    w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    if write:p.write_text(s.getvalue())
    else:assert p.read_text()==s.getvalue(),p
def controls():
    return read(d.parent/'tc/cbp/logs.json.xz')
def audit(data,key,old,native):
    log=data['log']
    assert 'Read 2400000 instrs' in log and 'PIPELINE_FILL_LATENCY = 10' in log
    if native and key[0] in 'ab':assert old[key+'_-1']==log
    epochs=log.split('EPOCH       Instr')[1].splitlines()[1:8]
    e=[]
    for j,a in enumerate(epochs):
        b=a.split()
        assert int(b[0])==j and int(b[1])==400000*(j<6)
        e.append([int(b[j]) for j in [2,4,5,10]])
    assert len(e)==7
    _,cond,err,charge=map(sum,zip(*e))
    cy,n,bad,wp=map(sum,zip(*e[1:]))
    rf=next(vals(data['rf']))
    assert rf[1:4]==[cond,err,charge] and not rf[5] and not rf[6],(key,rf)
    assert data['measured']==[n,bad,wp]
    return dict(window=key,sha256=data['sha'],warm_cond=e[0][1],instructions=2000000,cycles=cy,
                conditional=n,errors=bad,wrong_path=wp,**dict(zip('pieces all_cond all_errors all_wp suspect changed early affected_br worst zero_writes'.split(),rf)))
def measure(data,meta):
    f=Counter()
    l=Counter()
    a=Counter()
    t={name:Counter() for name in names}
    expensive={}
    prev=-1
    for r in vals(data['events']):
        seq,ordinal,tick,ex,pen,ready,issue,need,early,kind,ops,critical,depth,mf,mi,me,dist,lead,room,ra,rb,rc=r
        assert prev<seq<meta['pieces'] and 400000<ordinal<=2400000
        prev=seq
        gap=ex-tick
        assert 0<gap<=pen and max(ready,tick+10)==need<=issue<ex
        assert 0<=kind<=6 and 0<=early<=6 and (kind==2)==(dist>0)
        assert room<=lead and 0<=ops<=5
        assert not critical or mf<=mi<me<=ex
        f.update(misses=1,charge=pen,exec_ticks=gap,all_ready=kind==0,all_pure=kind<=1,
                 launch=kind<=1 and gap>=8,all_single=kind==2,all_room=room)
        if gap<32:continue
        expensive[seq]=r
        f.update(late=1,ticks=gap,first_ready=early<=1,ready4=kind==0,pure=kind<=1,
                 pure_ticks=gap*(kind<=1),one=kind==2,one_ticks=gap*(kind==2),
                 multi=kind==3,multi_ticks=gap*(kind==3),long_or_unknown=kind>3,
                 on_load=critical,load_ticks=gap*critical,room=room,positive=room>0,
                 queue=issue-need,over4=ops>4,unknown=kind==6)
    assert (f['misses'],f['charge'])==(meta['errors'],meta['wrong_path'])
    ids=set(expensive)
    for r in vals(data['loads']):
        seq,p,x,c,k,mf,mi,me,z,o,s,h,slow,began,upstream,pair,line,tie,ex1,ex2,v,w,v2,w2=r
        ids.remove(seq)
        ref=expensive[seq]
        assert [p,x,c]==ref[2:5] and k==ref[11] and [mf,mi,me]==ref[13:16]
        assert pair<=int(ref[9]==3) and line<=pair and tie<=pair
        gap=x-p
        assert (not k and not h) or (h>=1 and me>p+4)
        assert 0<=slow<=h and began<=h and all(0<=j<=6 for j in (o,s,v,w,v2,w2))
        l.update(expensive=1,ticks=gap,critical=k,on_load=gap*k,scalar=gap*z,service16=gap*bool(k and me-mi>=16),
                 earlier_slow=gap*upstream,started=gap*bool(k and mi+1<=p+4),chain2=gap*(h>=2),
                 match=gap*(o==5),pcmatch=gap*(s==5),paired=gap*pair,line=gap*line,tie=gap*tie,
                 both=gap*(v==w==5),bothpc=gap*(v2==w2==5))
        for j in range(7):l['state'+str(j)]+=gap*(o==j)
    assert not ids
    ids=set(expensive)
    for row,labels in itertools.zip_longest(vals(data['path']),vals(data['token'])):
        seq,duration,n,tr,choices,count,first,back,front,up,best,inner,by,greedy,full,prio=row
        ids.remove(seq)
        ref=expensive[seq]
        assert ref[3]-ref[2]==duration and [seq,duration]==labels[:2]
        assert 0<=count<=choices<=n and 0<=tr<=n and max(first,back,by,inner)<=best<=greedy<=full<=duration
        assert first<=front<=full and inner<=up<=full and 0<=prio<=duration
        a.update(expensive=1,ticks=duration,vertices=n,choices=choices,terminal=first,oldest=back,
                 terminals=front,upstream=up,best=best,inner=inner,already=by,greedy=greedy,all_loads=full,
                 priority=prio,interior_better=inner>=first+8,joint_only=full>=8 and best<2,
                 best_extra=best-first,group_extra=front-first,greedy_extra=greedy-first)
        assert len(labels)==41
        for j,name in enumerate(names):
            raw,trained,found,saving,same=labels[3+j*5:8+j*5]
            assert 0<=same<=found<=trained<=1 and 0<=saving<=best and 0<=raw<=best
            assert not same or raw==saving
            assert found or not saving
            if j in (0,1,6):assert raw==[first,back,best][(0,1,6).index(j)]
            if j==5:assert not labels[-1]%4 and labels[-1]<=252
            source='missing' if not trained else 'absent' if not found else 'retained' if same else 'alternate' if saving>=best else 'partial' if saving else 'useless'
            t[name].update(expensive=1,ticks=duration,best=best,direct=raw,trained=trained,found=found,
                           gain=saving,same=same,helped=saving>0)
            for bucket in ['missing','absent','retained','alternate','partial','useless']:
                t[name][bucket]+=(source==bucket)
                t[name][bucket+'_lost']+=(best-saving)*(source==bucket)
    assert not ids
    return dict(frontier={'all':f},loads={'all':l},leverage={'all':a},credit=t)
def evaluate(dest,records,flags,write):
    stock=controls()
    allrows=defaultdict(list)
    totals=defaultdict(Counter)
    meta=[]
    assert set(records)=={k+'_'+g for k in flags for g in groups}
    for key,data in sorted(records.items()):
        m=audit(data,key,stock,not dest.name.endswith('2'))
        meta.append(m)
        for metric,methods in measure(data,m).items():
            for name,c in methods.items():
                allrows[metric].append(dict(window=key,policy=name,**c))
                for g in [key[2:],'total']:totals[metric,g,name].update(c)
    report(dest/'runs.csv',meta,write)
    for metric,entries in allrows.items():
        report(dest/(metric+'.csv'),entries,write)
        report(dest/(metric+'_summary.csv'),[dict(group=g,policy=name,**c) for (tag,g,name),c in totals.items() if tag==metric],write)
    decisions=[]
    for metric,field,threshold,breadth in [('frontier','pure_ticks',10,10),('loads','match',10,10),('loads','both',10,10),
           ('leverage','best_extra',5,2),('leverage','group_extra',5,2),('leverage','greedy_extra',5,2)]:
        a=totals[metric,'total','all']
        wins=sum(1 for g in groups if (b:=totals[metric,g,'all'])['ticks']>0 and b[field]*100>=b['ticks']*breadth)
        decisions.append(dict(metric=metric,test=field,extra=a[field],ticks=a['ticks'],groups=wins,
                              passes=int(wins>=4 and a[field]*100>=threshold*a['ticks'])))
    t=totals['credit','total','merge']
    for base in ['terminal','oldest','longest','plain']:
        diff=t['gain']-totals['credit','total',base]['gain']
        wins=sum(totals['credit',g,'merge']['gain']>totals['credit',g,base]['gain'] for g in groups)
        decisions.append(dict(metric='credit',test='merge_vs_'+base,extra=diff,ticks=t['ticks'],groups=wins,
                              passes=int(wins>=4 and diff>0 and (base=='plain' or diff*100>=2*t['ticks']))))
    report(dest/'decisions.csv',decisions,write)
    print(dest.name,'verified',len(meta),'runs,',t['expensive'],'expensive mistakes. Merged choice passes all tests?',all(r['passes'] for r in decisions if r['metric']=='credit'))
def main():
    write='--write' in sys.argv
    args=[arg for arg in sys.argv[1:] if arg!='--write']
    assert args and args[0] in ('pilot','reserved','pilot2','reserved2') and len(args)<=2 and (not write or len(args)==2)
    dest=d/args[0]
    if write:dest.mkdir(exist_ok=True)
    file=dest/'observations.json.xz'
    flags='ab' if args[0].startswith('pilot') else 'c'
    if len(args)==2:
        with tempfile.TemporaryDirectory() as tmp:
            compile_all(Path(tmp))
            payload=generate(Path(tmp),Path(args[1]),flags)
        if not write:assert payload==read(file)
    else:payload=read(file)
    evaluate(dest,payload,flags,write)
    if write:file.write_bytes(lzma.compress(json.dumps(payload,sort_keys=True).encode(),preset=3))
if __name__=='__main__':main()
