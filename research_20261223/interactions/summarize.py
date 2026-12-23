#!/usr/bin/env python3
import csv,sys
from collections import Counter
for name in sys.argv[1:]:
    print(name)
    with open(name) as f: rows=list(csv.DictReader(f))
    for level in range(1,4):
        stats=Counter()
        print("Level",level,"data misses. Per 1000 instructions")
        metrics='errors linked_errors feed_l1miss feed_l2miss feed_lastmiss demand_misses within16 within64 has_feed feed_missed_l2 within_63_lines prev_direction prev_other_direction agreement generic unique_direction unique_irregular'.split()
        print('Program',*metrics)
        for r in rows:
            if r['window']!='error' or int(r['level'])!=level:continue
            stats.update({k:int(v) for k,v in r.items() if v.isdigit()})
            if level==2: print(r['program'],*['%.3f'%(1000*int(r[m])/int(r['instructions'])) for m in metrics])
        print('All',*['%.3f'%(1000*stats[m]/stats['instructions']) for m in metrics])
        print('Raw',*[stats[m] for m in metrics])
