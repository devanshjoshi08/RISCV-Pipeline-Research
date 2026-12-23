import sys,csv,hashlib,pathlib
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'slices.csv')))
for i in range(len(rows)//3):
 a,b,c=rows[i*3:i*3+3]; name=a['key'].rsplit('.',1)[0]
 assert [r['key'] for r in [a,b,c]]==[name+'.'+s for s in ('qweight','qzeros','scales')]
 for r in [a,b,c]: assert hashlib.sha256(pathlib.Path('cache',r['key']).read_bytes()).hexdigest()==r['sha256']
 print(name,a['ngroup'],a['nout'])
