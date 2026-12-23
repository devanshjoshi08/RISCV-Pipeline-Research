from pathlib import Path
import csv,sys,statistics
for path in sys.argv[1:]:
 rows=list(csv.DictReader(open(path)))
 def metric(r):
    x=lambda k:int(r[k])
    a=lambda k:100*x(k)/x('loads')
    b=lambda k:100*x(k)/x('pieces')
    c=lambda k:100*x(k+'_service')/(x('last')-x('first')+1)
    d=lambda k:100*x(k+'_conflicts')/x(k+'_ops') if x(k+'_ops') else 0.
    p=lambda k:x(k)/x('pieces')
    return [a('c1_ld'),a('c2_ld'),a('c3_ld'),a('two_ld'),a('three_ld'),a('revive8_ld'),a('revive11_ld'),p('age_bloom_cmps'),p('probes_parallel'),d('rank_w'),d('count_w'),d('look_r'),c('q8'),a('q8_wait32'),a('q16_wait32'),x('q8_maximum'),x('q16_maximum'),b('late_alias')]
 if not rows:continue
 l=['C1%','C2%','C3%','Y2%','Y3%','ph8%','ph11%','bloom','tag','rankW','cntW','read','util8','w8>32','w16>32','w8max','w16max','late%']
 print(path,*l)
 def show(k,y):print(k.ljust(22),*(f'{v:5.2f}' for v in y))
 if 'all' not in path and len(sys.argv)<=3:
    for r in rows:show(r['trace'],metric(r))
 show('equal-window',map(statistics.mean,zip(*map(metric,rows))))
 print('total_checks',sum(int(r['checks']) for r in rows),'worst',max((int(r['q8_maximum']),r['trace']) for r in rows))
