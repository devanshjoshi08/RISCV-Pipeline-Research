"""Regenerate the complete denominator and two direct screens from saved observations."""
from pathlib import Path
import argparse,csv,io,json,lzma
from run import batch,tc
import tarfile
here=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Run with checks enabled')
def table(rows):
    buf=io.StringIO()
    out=csv.DictWriter(buf,rows[0].keys(),lineterminator='\n')
    out.writeheader();out.writerows(rows)
    return buf.getvalue()
def save_logs(root,prior=None):
    result={}
    for p in root.glob('*.log'):
        text=p.read_text()
        if prior:
            old=(prior/p.name).read_text()
            assert old==''.join((' '.join(l.split(' ')[:-2])+'\n') if l.startswith('MATCH ') else l for l in text.splitlines(keepends=True))
        result[p.stem]=text
    return result
def summarize(data):
    items=[]
    cases=list(batch())
    # Compare the complete output stream, including native SITE records.
    native={}
    for key in ('second/core','second/validation','second/blind','cross/window'):
        with tarfile.open(tc/key/'native.tar.xz','r:xz') as source:
            for member in source:
                assert member.name.endswith('_native.log')
                k=member.name[:-11]
                assert k not in native
                native[k]=source.extractfile(member).read()
    assert set(native)=={r['program'] for r,m in cases}
    for r,m in cases:
        k=r['program']
        original=native[k]
        if k in data:
            assert b''.join(l for l in data[k].encode().splitlines(keepends=True) if not l.startswith(b'MATCH '))==original,k
        headline,=[l for l in original.decode().splitlines() if l.startswith('OBS ')]
        ref=dict(i.split('=') for i in headline.split()[1:])
        assert len(ref)==11 and all(r[f]==v for f,v in ref.items())
    assert set(data)=={r['program'] for r,m in cases if int(r['memory'])}
    for r,m in cases:
        k=r['program']; score={f:int(r[f]) for f in ('cycles','retired','memory')}
        d=dict(group=r['group'],program=k,**score,multiple_loads=0,dual_stores=0,previous_redirect=0,rival=0,
           all_disjoint=0,all_queued=0,all_stalled=0,all_nack=0,all_queued_or_nack=0,primary=0,
           all_result_input=0,all_ready=0,clean_ready=0)
        if k in data:
            lines=data[k].splitlines()
            obs,=[l for l in lines if l.startswith('OBS ')]
            tokens=dict(i.split('=') for i in obs.split()[1:])
            assert len(tokens)==11 and all(v==r[f] for f,v in tokens.items())
            hits=[l for l in lines if l.startswith('MATCH ')]
            assert len(hits)==score['memory']
            last=0
            for l in hits:
                t,s,lpc,span,h,b,q,stall,n,a,u,prior,ready,rival=map(int,l.split()[1:])
                assert last<t<=score['cycles'];last=t
                assert 0<h<65536 and h==(h|b|q|stall|n|a|ready)
                assert q&stall==stall and a&ready==ready and not (a&n or a&q or n&q)
                assert {prior,u,rival}<={0,1}
                multi=bool(h&(h-1))
                d['multiple_loads']+=multi
                d['dual_stores']+=u
                d['previous_redirect']+=prior
                d['rival']+=rival
                d['all_disjoint']+=h==b
                d['all_queued']+=h==q
                d['all_stalled']+=h==stall
                d['all_nack']+=h==n
                d['all_queued_or_nack']+=h==(q|n)
                d['primary']+=h==(b|q|n)
                d['all_result_input']+=h==a
                d['all_ready']+=h==ready
                d['clean_ready']+=h==ready and not(multi or u or prior or rival or b)
        items.append(d)
    totals=[]
    for k in ['old45','new9','eight','long','all','except_recursion']:
        rows=[r for r in items if k==r['group'] or k=='all' or (k=='except_recursion' and r['program']!='recursion')]
        sums={f:sum(r[f] for r in rows) for f in list(items[0])[2:]}
        record=dict(group=k,programs=len(rows),active=sum(r['memory']>0 for r in rows),**sums)
        for kind in ['memory','primary','clean_ready']:
            record[kind+'_per_ki']=f"{1000*sums[kind]/sums['retired']:.6f}"
            record[kind+'_atleast_01']=sum(10000*r[kind]>=r['retired'] for r in rows)
            record[kind+'_twenty_cycle_pct']=f"{2000*sums[kind]/sums['cycles']:.5f}"
        totals.append(record)
    return {'programs.csv':table(items),'summary.csv':table(totals)}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--logs',type=Path)
    p.add_argument('--prior',type=Path)
    p.add_argument('--save',action='store_true')
    opt=p.parse_args()
    archive=here/'logs.json.xz'
    if opt.save:
        assert opt.logs and not archive.exists()
        data=save_logs(opt.logs,opt.prior)
    else:
        data=json.loads(lzma.decompress(archive.read_bytes()))
        if opt.logs:assert save_logs(opt.logs,opt.prior)==data
    results=summarize(data)
    if opt.save:
        archive.write_bytes(lzma.compress(json.dumps(data,sort_keys=True).encode()))
        for name,s in results.items():(here/name).write_text(s)
    else:
        for name,s in results.items():assert (here/name).read_text()==s
    print('PASS 68 raw denominators, complete event counts and original summaries for all active images')
    print(results['summary.csv'],end='')
if __name__=='__main__':main()
