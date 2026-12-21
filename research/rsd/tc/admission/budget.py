"""Compare every tested design with each original same-budget raw baseline."""
from score import cases,st,ratio,fmt,math,writer
d=cases()
writer.writerow('cohort candidate baseline programs cycle_pct wins ties losses omit_min_pct omit_max_pct cycles errors mpki break_even_period_pct'.split())
for group,groups in [('dev26',{'dev26'}),('new',{'new'}),('transfer',{'transfer'}),('all45',{'dev26','new','transfer'})]:
    names=sorted({(g,p) for g,m,p in d if g in groups})
    for policy in ('ordinary','exit','back'):
        for m in ('ct','cl','lp'):
            for h in ('30','38'):
                for control in ('ct','cl','lp'):
                    rows=[(d[g,m,p][policy,h],d[g,control,p]['ordinary','30']) for g,p in names]
                    assert all(a['sha256']==b['sha256'] and a['instructions']==b['instructions'] for a,b in rows)
                    logs=[math.log(int(a['cycles'])/int(b['cycles'])) for a,b in rows]
                    omit=[ratio(logs[:i]+logs[i+1:]) for i in range(len(logs))]
                    def delta(k):return sum(int(a[k])-int(b[k]) for a,b in rows)
                    mpki=st.mean((int(a['direction_miss'])-int(b['direction_miss']))*1000/int(a['instructions']) for a,b in rows)
                    writer.writerow([group,m+'_'+policy+h,control+'_ordinary30',len(names),fmt(ratio(logs)),
                         sum(q<0 for q in logs),logs.count(0),sum(q>0 for q in logs),fmt(min(omit)),fmt(max(omit)),
                         delta('cycles'),delta('direction_miss'),fmt(mpki),fmt(100*math.expm1(-st.mean(logs)))])
