"""Rebuild provider summaries from archived logs and compare with the uninstrumented controls."""
import csv,hashlib,io,json,re,subprocess,sys,tarfile,tempfile
from collections import Counter,defaultdict
from pathlib import Path
if __package__:from .pack import here,decode,manifest
else:from pack import here,decode,manifest
s=here.parent.parent/'second'
names=('bank category updates regular vote_errors alt_save alt_cost post_save post_cost '
       'altered different_input replaced same_tag late late_error miskey_only evict_only '
       'init init_flip bypass_save bypass_cost new_outcome override source_opposite '
       'alt_opposite no_alloc pred_age modified_age wrong_offset').split()
classes=['base','implicit','other_block_or_offset','other_offset','identical','different_history','other_start']
def controls(g):
    tag='confirmation' if g=='eight' else g
    for d,m in zip([s/{'old45':'loop','new9':'validation','eight':'blind'}[g]/'guard.tar.xz',s/'exits'/(tag+'.tar.xz')],['exit','literalE']):
        with tarfile.open(d,'r|xz') as ar:
            for f in ar:
                suffix='_'+m+'.log'
                if f.name.endswith(suffix):
                    yield (f.name[:-len(suffix)],m),ar.extractfile(f).read()
def report(table,destination,name,source=here):
    t=io.StringIO()
    w=csv.DictWriter(t,list(table[0]),lineterminator='\n')
    w.writeheader();w.writerows(table)
    if destination:
        with (destination/name).open('x') as f:f.write(t.getvalue())
    else:assert t.getvalue()==(source/name).read_text(),name
def reduce_rows(data,keys):
    sums=defaultdict(Counter)
    for r in data:
        sums[tuple(r[k] for k in keys)].update({k:r[k] for k in names[2:]})
    return [dict(zip(keys,k),**sums[k]) for k in sorted(sums)]
def main():
    out=Path(sys.argv[2]) if sys.argv[1:2]==['--write'] else None
    path=Path(sys.argv[3]) if len(sys.argv)==4 else None
    rows=[];ports=[];first=[]
    digests={(r['program'],r['mode']):r for r in csv.DictReader((here/'digests.csv').open())} if path is None else {}
    with tempfile.TemporaryDirectory() as work:
        binary=Path(work)/'read'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror',here/'read.cc','-o',binary],check=True)
        for g in ['old45','new9','eight']:
            reference=dict(controls(g))
            for record in manifest(g):
                p=record['program']
                for m in ['exit','literalE']:
                    r=reference.pop((p,m))
                    name=p+'_'+m
                    if path:raw=(path/g/(name+'.log')).read_bytes()
                    else:
                        raw=decode((here/'logs'/(name+'.xz')).read_bytes())
                        check=digests.pop((p,m))
                        assert check['group']==g and hashlib.sha256(raw).hexdigest()==check['corrected_sha256']
                        earlier=re.sub(rb'^D .*\n',b'',raw,flags=re.M)
                        assert int(check['delta_flags'])==0
                        assert hashlib.sha256(earlier).hexdigest()==check['first_sha256']
                    job=subprocess.run([binary,str(int(m=='literalE'))],input=raw,capture_output=True)
                    assert job.returncode==0,(name,job.stderr[-350:])
                    residual=job.stderr
                    counts=re.findall(rb'^W (\d+) (\d+) (\d+)\n',residual,re.M)
                    discrepancy=re.findall(rb'^D (\d+) (\d+)\n',residual,re.M)
                    assert [int(i) for i,_,_ in counts]==list(range(6))
                    assert sorted(int(i) for i,_ in discrepancy)==list(range(1,6))
                    diff={int(i):int(n) for i,n in discrepancy}
                    base=int(counts[0][1])
                    header=dict(group=g,program=p,mode=m)
                    for bank,n,c in counts:
                        ports.append(dict(header,bank=int(bank),writes=int(n),consecutive=int(c),changed_probe_readout=diff.get(int(bank),0)))
                    f=re.findall(rb'^F (.+)\n',residual,re.M)
                    assert len(f)<=1
                    if f:
                        fields='cycle bank pc history row requested present start allocation last_at_read_row last_at_request_row changed evicted actual'.split()
                        line=f[0].decode().split()
                        assert len(fields)==len(line)
                        first.append(dict(header,**dict(zip(fields,line))))
                    residual=re.sub(rb'^F .*\n',b'',residual,flags=re.M)
                    clean=re.sub(rb'^[WD] .*\n',b'',residual,flags=re.M)
                    if m=='exit':clean=clean.replace(b'QUANT 0\n',b'')
                    assert clean==r,(p,m)
                    subtotal=0
                    for values in csv.reader(io.StringIO(job.stdout.decode())):
                        assert len(values)==len(names)
                        row=dict(zip(names,map(int,values)))
                        row['category']=classes[row['category']]
                        assert row['late']>=row['miskey_only']+row['evict_only']
                        rows.append(dict(header,**row))
                        subtotal+=row['updates']
                    assert subtotal==base
            assert not reference
            print(g,'exact provider replays checked')
    assert not digests
    report(rows,out,'counts.csv')
    report(ports,out,'ports.csv')
    report(first,out,'first.csv')
    for label,keys in [('programs',['group','program','mode']),('categories',['group','mode','category']),('summary',['group','mode'])]:
        report(reduce_rows(rows,keys),out,label+'.csv')
if __name__=='__main__':main()
