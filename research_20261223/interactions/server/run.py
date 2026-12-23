import sys,csv,hashlib,pathlib,subprocess,os
P=pathlib.Path
kind=sys.argv[1]
source,root=('server_prefix','server') if kind=='short' else ('server_long','server_long')
total,warm=(3000000,750000) if kind=='short' else (8000000,3000000)
if len(sys.argv)>2:total,warm=map(int,sys.argv[2:4])
if os.getenv('INSERT'):kind+='_insert'
tmp=P('.paths.tmp')
with open(f'{kind}.csv.tmp','w') as dest,open(f'{kind}_paths.csv.tmp','w') as paths:
 print('program,page_digest,history_digest,strict_hit',file=paths)
 for i,v in enumerate(csv.DictReader(open(f'../../inputs/{source}.csv'))):
    p=P(f'../../scratch/traces/{root}')/v['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
    line=subprocess.check_output(['./stlb',str(p),v['name'],str(total),str(warm),str(tmp)],text=True)
    dest.write(line if not i else line.split('\n',1)[1]);dest.flush()
    paths.write(tmp.read_text());paths.flush();tmp.unlink()
    print(v['name'],flush=True)
for n in [kind,kind+'_paths']:P(n+'.csv.tmp').replace(n+'.csv')
