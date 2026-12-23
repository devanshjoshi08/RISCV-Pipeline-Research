from pathlib import Path
import sys,csv,hashlib,time,subprocess
here=Path(__file__).resolve().parent
base=here.parents[1]
def inputs(source,window):
    table=base/'inputs'/(source+'_windows.csv')
    for r in csv.DictReader(table.open()):
        if window!='*' and r['window']!=window:continue
        p=base/'scratch/traces'/source/r['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['gzip_sha256']
        yield p,p.stem,int(r['instructions'])
if __name__=='__main__':
    exe,dest,sets,window,*args=sys.argv[1:]
    tmp=here/(dest+'.tmp');now=time.monotonic();h=None
    with tmp.open('w') as f:
        for source in sets.split(','):
            for p,n,count in inputs(source,window):
                v=subprocess.run([here/exe,p,n,str(count),*args],check=True,capture_output=True,text=True)
                header,rows=v.stdout.split('\n',1)
                if not h:h=header;print(h,file=f)
                assert header==h and (rows.strip() or args==['sites'])
                f.write(rows);f.flush()
                print(round(time.monotonic()-now,2),n,flush=True)
    tmp.replace(here/dest)
