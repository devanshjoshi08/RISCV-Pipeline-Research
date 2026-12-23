"""Produce concise sensitivity and reproduction diagnostics."""
from pathlib import Path
import csv
d=Path(__file__).parent
def check():
    q={(r['name'],int(r['crack']),int(r['mode'])):r for r in csv.DictReader((d/'simd_commit.csv').open())}
    for (n,w,m),a in q.items():
        if m!=0:continue
        b=q[n,w,3]
        assert all(a[k]==b[k]for k in ['name','gzip','crack','instructions','uops','roi_extra_parts','source_conflicts','non_simd_consumers','repeated_writes','cond'])
        assert a['non_simd_consumers']=='0'
        cycles=int(a['roi_cycles']),int(b['roi_cycles'])
        saved=cycles[0]-cycles[1]
        yield [n,w,*cycles,saved,round(100*saved/cycles[0],4),a['misses'],b['misses'],a['source_conflicts'],b['fragile'],b['summed_wait'],b['shorter_late']]
if __name__=='__main__':
    print('case,crack,direct,held,saved,cycle_drop_pct,direct_miss,held_miss,mixed_version_reads,earlier,sum_issue_ready_shift,held_pieces_earlier_than_prior')
    for x in check():print(*x,sep=',')
