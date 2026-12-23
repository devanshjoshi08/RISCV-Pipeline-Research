import glob,csv,sys
from collections import Counter
from fold_screen import variants
def report(label):
 rows=[r for path in sorted(glob.glob('fold-'+label+'-*.csv')) for r in csv.DictReader(open(path))]
 names=sorted(set((r['trace'],r['seed']) for r in rows));print(label,len(names))
 print("variant errors gain wins changes raw_gain lm_gain tsc_gain base_change bank_change writes")
 keys='miss changed tage longest tsc base provider writes'.split()
 for j,key in enumerate(variants):
    tab=[r for r in rows if int(r['mode'])==j]
    if not tab:continue
    val={k:sum(int(r[k]) for r in tab) for k in keys}
    if not j:ref=val
    print(key,val['miss'],ref['miss']-val['miss'],sum(int(r['ref'])>int(r['miss']) for r in tab),val['changed'],*[ref[k]-val[k] for k in keys[2:5]],*[val[k]-ref[k] for k in keys[5:]])
if __name__=='__main__':
 for i in sys.argv[1:] or ['P']:report(i)
