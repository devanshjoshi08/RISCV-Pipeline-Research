from pathlib import Path
import csv
D=Path(__file__).resolve().parent
for ds in ['server','spec26','gtrace_v2']:
    def read(tag):return list(csv.DictReader((D/f'{ds}_{tag}.csv').open()))
    a={r['trace']:r for r in read('pilot') if r['kind']=='7'}
    b={r['trace']:r for r in read('source') if r['kind']=='7'}
    c=read('links')
    assert set(a)==set(b)=={r['trace']for r in c}
    assert all(a[r['trace']]['baseline']==b[r['trace']]['miss']==r['misses']for r in c)
    assert all(a[r['trace']]['n']==b[r['trace']]['n']==r['n']for r in c)
    print(ds,'offers saved lost new_target_pair_saved chosen_saved chosen_lost net wins unique')
    for k in dict.fromkeys(r['model']for r in c):
        x=[r for r in c if r['model']==k]
        def s(m):return sum(int(r[m])for r in x)
        print(k,*[s(m)for m in 'offer saved lost newfix fix harm'.split()],s('fix')-s('harm'),sum(int(r['fix'])>int(r['harm']) for r in x),s('exclusive_raw'))
