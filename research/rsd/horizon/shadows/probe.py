"""Probe and check all exercised RV32 one-instruction forward skips."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,hashlib,csv,io,tempfile,subprocess
d=Path(__file__).resolve().parent
tc=d.parents[1]/'tc'
sys.path.insert(0,str(tc/'cross'))
from run import manifest
groups=['old45','new9','eight','long']
fields='seen regular eligible taken late newsrc oldrd early used killed end local_cycles'.split()
def cases():
    for g in groups:
        for item in manifest(g):yield g,item
def compute(paths):
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'run'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',d/'shadow.cc','-o',exe],check=True)
        for g,item in cases():
            p=item['program']
            path=paths[groups.index(g)]
            def load(ext):
                data=(path/(p+'.'+ext)).read_bytes()
                assert hashlib.sha256(data).hexdigest()==item[ext+'_sha256']
                return data
            blob=load('rom')+load('trace')
            assert len(blob)==65536+24*int(item['instructions'])
            run=subprocess.run([exe],input=blob,capture_output=True)
            assert not run.returncode,(p,run.stderr)
            for row in csv.reader(io.StringIO(run.stdout.decode())):
                lv,pc,*rest=map(int,row)
                assert len(rest)==len(fields)
                yield dict(group=g,program=p,load=lv,pc=pc,**dict(zip(fields,rest)))
def report(name,rows,write):
    out=io.StringIO()
    w=csv.DictWriter(out,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    if write:
        with (d/name).open('x') as dest:dest.write(out.getvalue())
    else:assert (d/name).read_text()==out.getvalue()
def main(args):
    write=args[:1]==['--write']
    dirs=list(map(Path,args[int(write):]))
    if dirs:
        assert len(dirs)==4
        rows=list(compute(dirs))
    else:
        assert not write
        rows=[{k:v if k in ('program','group') else int(v) for k,v in row.items()} for row in csv.DictReader((d/'sites.csv').open())]
    reference={(r['program'],int(r['pc']),l):r for r in csv.DictReader((d.parent/'diamond/shapes.csv').open()) if int(r['offset'])==8 for l in (3,8)}
    totals=defaultdict(Counter)
    for r in rows:
        g,p,l=r['group'],r['program'],r['load']
        old=reference.pop((p,r['pc'],l))
        assert old['group']==g and int(old['count'])==r['seen']
        assert r['regular']==(r['seen'] if old['shape']=='one_alu' else 0)
        assert r['eligible'] in (0,r['regular'])
        if r['eligible']:assert r['taken']==int(old['taken'])
        assert r['late']==r['newsrc']+r['oldrd']
        assert r['newsrc']<=r['taken'] and r['oldrd']<=r['eligible']-r['taken']
        assert r['early']<=min(r['late'],r['used'],r['local_cycles'])
        assert r['eligible']==r['used']+r['killed']+r['end']
        totals[g,p,l].update({f:r[f] for f in fields})
    assert not reference
    records=[]
    for g,item in cases():
        n=int(item['instructions']);p=item['program']
        for l in (3,8):
            t=totals.pop((g,p,l),Counter())
            records.append(dict(group=g,program=p,load=l,instructions=n,**{f:t[f] for f in fields},over=int(t['early']*10000>=n)))
    assert not totals and len(records)==136
    summary=[]
    for l in (3,8):
        batch=[r for r in records if r['load']==l]
        t={a:sum(r[a] for r in batch) for a in ['instructions',*fields,'over']}
        maxrow=max(batch,key=lambda r:r['early'])
        summary.append(dict(load=l,**t,largest=maxrow['program'],largest_count=maxrow['early']))
    report('sites.csv',rows,write);report('programs.csv',records,write);report('summary.csv',summary,write)
    print(len(rows),'site/latency pairs checked')
if __name__=='__main__':main(sys.argv[1:])
