#!/usr/bin/env python3
import pathlib,sys,csv,hashlib,subprocess,time
base=pathlib.Path(__file__).resolve().parent
root=base.parents[1]
sources={
 'spec26':('inputs/spec26_prefix.csv','spec26'),
 'spec17':('inputs/spec17_prefix.csv','spec17'),
 'server':('inputs/server_prefix.csv','server'),
 'gtrace':('inputs/gtrace_v2_prefix.csv','gtrace_v2'),
 'graph':('inputs/Graph_prefix.csv','Graph'),
 'ai':('frontier/ai/first.csv','frontier_ai'),
}
def cases(suite):
    table,sub=sources[suite]
    for r in csv.DictReader(open(root/table)):
        if suite=='spec17':
            p=root/'scratch/traces'/sub/r['subset']/(r['program']+'.xz');name=r['file'].split('.champsimtrace')[0]
        else:
            p=root/'scratch/traces'/sub/r['path'];name=r['name']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],p
        yield p,name
if __name__=='__main__':
    tool,dest,suites,*args=sys.argv[1:]
    dest=base/dest;tmp=dest.with_suffix('.csv.tmp');header=None
    start=time.monotonic()
    with tmp.open('w') as out:
        for suite in suites.split(','):
            count=0
            for p,name in cases(suite):
                x=subprocess.run([base/tool,p,name,suite,*args],capture_output=True,text=True)
                if x.returncode:raise RuntimeError((p,x.returncode,x.stderr))
                h,rows=x.stdout.split('\n',1)
                if not header:print(h,file=out);header=h
                assert h==header and rows.strip()
                out.write(rows);out.flush();count+=1
            print(round(time.monotonic()-start,2),suite,count,flush=True)
    tmp.replace(dest)
