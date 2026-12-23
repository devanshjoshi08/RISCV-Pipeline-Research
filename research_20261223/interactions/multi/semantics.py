from pathlib import Path
import csv,sys,hashlib,subprocess,collections
here=Path(__file__).resolve().parent
base=here.parents[1]
def launch(phase='1'):
    manifest={Path(row['path']).stem:row for row in csv.DictReader((base/'inputs/cbp_windows.csv').open())}
    def trace(member):
        row=manifest[member]
        p=base/'scratch/traces/cbp'/row['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['gzip_sha256']
        return p
    samples=['media_1','media_2','media_0','fp_2']
    path=here/f'semantic_{phase}.csv'
    rows=[]
    header=None
    for sample in samples:
        member=sample+'_'+phase
        if member not in manifest:continue
        res=subprocess.check_output([here/'semantic',trace(sample+'_0'),trace(member),member],text=True)
        v=csv.DictReader(res.splitlines())
        if header is None:header=v.fieldnames
        assert header==v.fieldnames
        rows.extend(v)
    with path.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=header,lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    return rows
def summary(rows):
    samples=sorted(set(r['name'] for r in rows))
    for sample in samples:
        for key,check in [('all',lambda r:True),('unique',lambda r:r['candidates']=='1'),('strict',lambda r:r['strict']=='1')]:
            use=[r for r in rows if r['name']==sample and check(r)]
            def total(col):return sum(int(x[col]) for x in use)
            counts=collections.Counter()
            for r in use:counts[r['op'].split('(')[0]]+=int(r['roi'])
            print(sample,key,'pcs',len(use),'train',total('train'),'test',total('test'),'unknown',total('missing'),'err',total('errors'),'roi',total('roi'),total('roi_errors'),'common',counts.most_common(6))
if __name__=='__main__':summary(launch(sys.argv[1] if len(sys.argv)>1 else '1'))
