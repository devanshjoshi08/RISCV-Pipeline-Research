from pathlib import Path
import csv,statistics,hashlib,subprocess,sys
here=Path(__file__).resolve().parent
base=here.parents[1]
def launch(suite):
    with (base/'frontend'/(suite+'_census.csv')).open()as f:manifest=list(csv.DictReader(f))
    out=[]
    for row in manifest:
        name=row['name'];p=base/'scratch/edges'/suite/(name+'.edge')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['edge_sha256']
        result=subprocess.check_output([here/'front.tmp',p,row['instructions'],str(int(suite.startswith('gtrace')))],text=True)
        out.append(dict(name=name,**dict(csv.reader(result.splitlines()))))
    with (here/(suite+'.csv')).open('w')as f:
        w=csv.DictWriter(f,fieldnames=out[0].keys(),lineterminator='\n');w.writeheader();w.writerows(out)
    return out
def report(suite):
    data=list(csv.DictReader((here/(suite+'.csv')).open()))
    print(suite,len(data))
    for field in ['rets','matched','misses128','misses1024','misses8k','sites','seen_taken','seen_miss8k','same_miss8k','same_cond_miss8k','uncond','fit_miss128','fit_miss8k','fit_miss8k_lmiss','fit_miss8k_imiss','fit_short_chain','core','core_user','core_miss128','core_miss128_prev_miss','core_miss128_256_miss','core_miss8k','core_miss8k_lmiss_imiss']:
        rates=[1000*int(row[field])/int(row['instructions']) for row in data]
        print(field,*(round(x,4)for x in (statistics.mean(rates),statistics.median(rates),max(rates))),data[rates.index(max(rates))]['name'])
if __name__=='__main__':
    if sys.argv[1]=='run':subprocess.run(['clang++','-O3','-std=c++20','-Wall','-Wextra',here/'front.cc','-o',here/'front.tmp'],check=True)
    for a in sys.argv[2:]:
        if sys.argv[1]=='run':launch(a)
        report(a)
