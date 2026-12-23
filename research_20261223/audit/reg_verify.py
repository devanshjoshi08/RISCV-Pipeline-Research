"""Check independent register timing against the guarded DPC4 panel."""
import csv,sys
from reg_norm import HERE,CHOICE,MODES,CFG
def load(p):return list(csv.DictReader(p.open()))
def main():
    original=HERE.parent/'correction'
    primary={(r['case'],r['mode']):r for r in load(original/'pilot_timing.csv')if r['config']==CFG}
    maps={(r['case'],r['mode']):r for r in load(original/'pilot_map.csv')}
    rows={(r['subject'],r['mode'],int(r['normalized'])):r for r in load(HERE/'reg_norm.csv')}
    assert len(rows)==24
    print('subject,mode,cycles,first_detailed,touched,written,peak_extra,guard_blocks,matched_blocks,matched_cycles,common_misses,tail_misses,changed_producers,byte_mismatches')
    for label,name in CHOICE.items():
        raw=rows[label,'raw',0]
        for mode in MODES:
            orig=primary[name,mode];source=maps[name,mode]
            a,b=[rows[label,mode,j]for j in (0,1)]
            assert a['sha256']==b['sha256']==source['trace']
            assert orig['instructions']==a['roi_instructions']and orig['cycles']==a['roi_cycles']
            assert int(orig['misses'])==int(a['common_misses'])+int(a['tail_misses'])
            assert int(a['class_diff'])==int(b['class_diff'])==0
            assert int(a['effective_peak'])+int(a['minfree'])==288
            assert int(b['effective_peak'])<=288 and int(b['effective_peak'])+int(b['minfree'])>=288
            assert int(a['first'])==int(a['warm'])==int(a['warmlast'])+1
            assert all(r[k]==raw[k]for r in (a,b)for k in ('first','warmup_cycles','branch_hash','miss_hash','common_branches','common_misses'))
            assert all(int(r['fetched_last'])<1008192 and int(r['renamed_last'])<1008192 for r in (a,b))
            assert all(int(r['touched'])+int(r['final_tax'])==int(r['normalized_names'])for r in (a,b))
            assert int(a[{'raw':'diff_raw','full':'diff_parent','last':'diff_parent','byte':'diff_byte'}[mode]])==0
            print(label,mode,a['roi_cycles'],int(a['first'])+1,a['touched'],a['destnames'],a['maximum'],a['blocked'],b['blocked'],b['roi_cycles'],a['common_misses'],a['tail_misses'],a['diff_raw'],a['diff_byte'],sep=',')
    early=load(HERE/'reg_triangle.csv')
    assert len(early)==5
    for row in early:
        mode=row['mode'];b=rows['triangle',mode if mode!='identity'else 'raw',0]
        assert all(row[k]==b[k]for k in ('first','probes','large','maxid','roi_cycles','roi_instructions','touched','destnames','minfree','maximum','blocked'))
        assert row['sha256']==maps[CHOICE['triangle'],mode]['trace']
if __name__=='__main__':main()
