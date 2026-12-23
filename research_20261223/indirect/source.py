from pilot import root,build
import hashlib,csv,sys,subprocess
sys.path.insert(0,str(root/'frontend'))
from extract import unpack
stem='links' if '--links' in sys.argv else 'source'
if stem=='links':sys.argv.remove('--links')
bin=build(stem)
for ds in sys.argv[1:] or ['server','gtrace_v2','spec26']:
    manifest={r['name']:r for r in csv.DictReader((root/'inputs'/(ds+'_prefix.csv')).open())}
    with (root/'indirect'/(ds+'_'+stem+'.csv')).open('w') as f:
        subprocess.run([bin,'header','0','0','0'],check=True,stdout=f)
        for r in csv.DictReader((root/'frontend'/(ds+'_census.csv')).open()):
            m=manifest[r['name']];src=root/'scratch/traces'/ds/m['path']
            assert hashlib.sha256(src.read_bytes()).hexdigest()==m['sha256']
            edge=root/'scratch/edges'/ds/(r['name']+'.edge')
            assert hashlib.sha256(edge.read_bytes()).hexdigest()==r['edge_sha256']
            width=512 if ds=='spec26' else 64
            res=unpack(src,int(r['instructions']),width,[bin,edge,r['name'],r['instructions'],str(width)])
            print(res.split('\n',1)[1],file=f,flush=True)
    if stem=='links':continue
    v=[r for r in csv.DictReader((root/'indirect'/(ds+'_'+stem+'.csv')).open())if r['kind']=='7']
    q={r['trace']:r for r in csv.DictReader((root/'indirect'/(ds+'_pilot.csv')).open())if r['kind']=='7'}
    for r in v:assert int(r['miss'])==int(q[r['trace']]['baseline'])
    print(ds,{k:sum(int(r[k])for r in v)for k in list(v[0])[4:]},flush=True)
