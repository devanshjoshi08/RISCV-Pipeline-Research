"""Summarize counterfactual predictions separately from leader cycle times."""
from pathlib import Path
import csv,statistics as st
here=Path(__file__).resolve().parent
with (here/'scores.csv').open() as f:
    rows=list(csv.DictReader(f))
assert __debug__ and len(rows)==44
def get(s,k):
    return {r['program']:r for r in rows if r['stage']==s and r['leader']==str(k)}
for s in ('shadow','targets'):
    for k in (30,38):
        a=get(s,k)
        assert len(a)==11
        def total(key):return sum(int(r[key]) for r in a.values())
        delta=total('p12_errors')-total('raw_errors')
        assert delta==total('regressed')-total('corrected')
        print(s,k,*[f'{x}={total(x)}' for x in ('retired','conditional_hits','unmarked_fallthroughs','disagree29','filtered_disagree29','active','raw_errors','p12_errors')],
              'P12-raw',delta)
        if s=='targets':
            print('BTB updates',total('btb_requests'),'taken',total('btb_taken'),'writes',total('btb_writes'),'overflow',total('overflow'))
for x,k,y,m in [('shadow',38,'shadow',30),('targets',38,'targets',30),('targets',30,'shadow',30),('targets',38,'shadow',38)]:
    a,b=get(x,k),get(y,m)
    ratio=[int(v['cycles'])/int(b[p]['cycles']) for p,v in a.items()]
    delta=sum(int(v['raw_errors' if k==30 else 'p12_errors'])-int(b[p]['raw_errors' if m==30 else 'p12_errors']) for p,v in a.items())
    print(x,k,'vs',y,m,'leader cycles',f'{(st.geometric_mean(ratio)-1)*100:+.6f}%','wins',sum(r<1 for r in ratio),'ties',ratio.count(1),'miss delta',delta)
