"""Check and summarize the matched-row challenge, per equal-sized window."""
from pathlib import Path
from statistics import mean,median
from collections import defaultdict,Counter
import csv,sys
HERE=Path(__file__).resolve().parent
def grid(path):
    rows=defaultdict(dict)
    for line in csv.DictReader(path.open()):
        key=(int(line['slots']),line['sample'],line['name'])
        assert line['mode']not in rows[key]
        rows[key][line['mode']]={k:int(v)for k,v in line.items()if k not in('sample','name','sha256','mode')}
    for key,d in rows.items():
        assert set(d)=={'raw','prototype','raw32','packed32','plain96','plain105'}
        assert len({r['stores']for r in d.values()})==1
        assert 0<=d['packed32']['advanced']<=d['packed32']['paired']<=d['packed32']['attempts']
        assert d['packed32']['advanced']+d['packed32']['src_drained']==d['packed32']['paired']
        assert d['packed32']['draining']>=d['packed32']['src_drained']>=d['packed32']['dst_drained']
        assert d['packed32']['split']==d['raw32']['split']<=d['plain96']['split']==d['plain105']['split']
        assert all(r['peak']<=r['rows']for r in d.values())
    return rows
def main():
    rows=grid(HERE/'store_check.csv')
    assert len(rows)==24
    print('slots,sample,name,raw32,packed32,plain96,plain105,saved_vs_raw,saved_vs_96,saved_vs_105,split32,split16')
    for slots in (0,16):
        summary=defaultdict(list);totals=Counter()
        for (s,phase,name),r in rows.items():
            if s!=slots:continue
            base,candidate,x,y=[r[k]['cycles']for k in ('raw32','packed32','plain96','plain105')]
            vals=[100*(1-candidate/t)for t in (base,x,y)]
            print(slots,phase,name,base,candidate,x,y,*[format(z,'.5f')for z in vals],r['packed32']['split'],r['plain105']['split'],sep=',')
            for key,v in zip(('raw','96','105'),vals):summary[key].append(v)
            totals.update(r['packed32']);totals.update(plain_split=r['plain105']['split'],plain_rows=r['plain105']['payload_rows'],base=base,x=x,y=y)
        for k,v in summary.items():
            print(slots,k,'mean',round(mean(v),5),'median',round(median(v),5),'wins',sum(i>0 for i in v),'ties',v.count(0),'worst',round(min(v),5),'best',round(max(v),5),file=sys.stderr)
        print(slots,dict(totals),file=sys.stderr)
if __name__=='__main__':main()
