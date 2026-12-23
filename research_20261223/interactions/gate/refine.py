from pathlib import Path
import csv
for p in sorted(Path(__file__).resolve().parent.glob('refine_*.csv')):
    with p.open()as f:rows=list(csv.DictReader(f))
    print(p.stem)
    for w,q in [(8,4),(8,8),(4,4)]:
        use=[r for r in rows if int(r['w_bits'])==w and int(r['out_bits'])==q]
        v={k:sum(int(r[k]) for r in use)for k in rows[0]}
        d=int(use[0]['d'])
        print(w,q,'zeros oracle dynamic zonly burst1 burst4',*(round(100*x,3) for x in [v['zero']/v['count'],v['oracle_scale_bits']/v['bits'],v['saved_bits']/v['bits'],v['saved_zeros_only']/v['bits'],v['saved_line_bits']/(d*v['bits']),v['saved_line_bits4']/(d*v['batches4']*w)]))
