from pathlib import Path
import csv,hashlib,os,subprocess
root=Path(__file__).resolve().parents[1]
bin=root/'scratch/bin/ai_recheck'
bin.parent.mkdir(exist_ok=True,parents=True)
subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-Wall','-Wextra','-O3',root/'replication/ai.cc','-lz','-o',bin],check=True)
out=root/'replication/ai.csv'
fields='name loads stores any_high_addr high_pc l1m smiss load_miss_cold unaligned32 dup_addr min_ea max_ea repeat repeat_miss long long_periodic strict3 long_periodic_miss previous_different_pc modal_period_count prev_same_pc miss_prev_same_pc half_line_alternation d1 n1 d2 n2'.split()
with out.open('w') as f:
    f.write(','.join(fields)+'\n');f.flush()
    for row in csv.DictReader((root/'frontier/ai/first.csv').open()):
        raw=root/'scratch/traces/frontier_ai'/row['path']
        assert hashlib.sha256(raw.read_bytes()).hexdigest()==row['sha256']
        subprocess.run([bin,raw,row['name']],stdout=f,check=True)
source={r['name']:r for r in csv.DictReader((root/'frontier/ai/survey.csv').open()) if r['rank']=='0'}
for r in csv.DictReader(out.open()):
    for k in ['loads','stores','l1m','repeat','repeat_miss','long','long_periodic']:
        assert r[k]==source[r['name']][k],(r['name'],k,r[k],source[r['name']][k])
    print(r['name'][:19],r['any_high_addr'],*[round(100*int(r[k])/int(r['loads']),1) for k in ['long_periodic','strict3','long_periodic_miss','previous_different_pc','modal_period_count','half_line_alternation']],r['d1'],r['d2'])
