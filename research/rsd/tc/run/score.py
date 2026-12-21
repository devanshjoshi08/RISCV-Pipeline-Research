"""Program-paired effects. Positive = more cycles, misses, or recoveries."""
import math,csv,sys,statistics as st
from pathlib import Path
here=Path(__file__).resolve().parent
assert __debug__
def rows(k):
    with (here/(k+'.csv')).open() as f:
        out={}
        for r in csv.DictReader(f):
            key=r['program'],r['model']+r['mode']
            assert key not in out
            out[key]=r
        return out
def ratio(xs):return math.expm1(st.mean(math.log(q) for q in xs))*100
def pct(v):return f'{v:+.6f}'
def group(tag,data):
    names=sorted(set(k for k,v in data))
    arms=sorted(set(v for k,v in data))
    assert len(data)==len(names)*len(arms)
    pairs=[(a,'ct30') for a in arms if a!='ct30']
    for y in ['ct31','ct35','ct36','ct39','cl30','cl31','lp30','lp38']:
        pairs.append(('ct38',y))
    pairs+=[('ct31','ct32'),('ct31','cl30'),('cl31','cl30'),('lp31','lp30'),('lp38','lp30'),('lp38','lp31')]
    if 'cl38' in arms:pairs+=[('cl38','cl30'),('cl38','cl31'),('cl38','ct38'),('ct41','ct38')]
    if 'ct41' in arms:pairs.extend(('ct41',b) for b in ('cl30','cl31','lp30','lp31','lp38','ct35','ct36','ct39'))
    for a,b in pairs:
        diff=[]
        def get(p,k,arm):return int(data[p,arm][k])
        def total(k):return sum(get(p,k,a)-get(p,k,b) for p in names)
        for p in names:
            x,y=data[p,a],data[p,b]
            for k in ['instructions','conditional','sha256','jumps_before_goal']:assert x[k]==y[k]
            diff.append(get(p,'cycles',a)/get(p,'cycles',b))
        win=sum(v<1 for v in diff);lose=sum(v>1 for v in diff);count=win+lose
        tail=min(1,2*sum(math.comb(count,i) for i in range(min(win,lose)+1))/2**count)
        omitted=[ratio(diff[:i]+diff[i+1:]) for i in range(len(diff))]
        misses=[get(p,'direction_miss',a)-get(p,'direction_miss',b) for p in names]
        writer.writerow([tag,a,b,len(names),pct(ratio(diff)),pct((st.median(diff)-1)*100),win,diff.count(1),lose,
            f'{tail:.6f}',pct(min(omitted)),pct(max(omitted)),names[diff.index(min(diff))],names[diff.index(max(diff))],
            total('cycles'),sum(misses),pct(st.mean(1000*m/get(p,'instructions',a) for p,m in zip(names,misses))),
            sum(m<0 for m in misses),misses.count(0),sum(m>0 for m in misses),
            total('target_miss'),total('jump_miss_before_goal'),total('memory_recoveries'),total('decode_flushes')])
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow('cohort candidate reference programs geo_cycle_pct median_cycle_pct wins ties losses sign_2s omit_min_pct omit_max_pct strongest weakest delta_cycles delta_errors mean_delta_mpki fewer_errors same_errors more_errors delta_target delta_jump delta_memory delta_decode'.split())
old={}
for tag in ['dev','eight','new']:
    cohort=rows(tag)
    if tag!='new':old.update(cohort)
    group(tag,cohort)
group('development26',old)
for tag,base in [('extra26',old),('extra11',rows('new'))]:
    extra=rows('extra_dev')|rows('extra_eight') if tag=='extra26' else rows('extra_new')
    group(tag,base|extra)
