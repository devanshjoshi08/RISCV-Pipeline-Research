"""Generate separately from SPEC17 raw data. Verify witness identity before comparing restrictions."""
from onehot import *
import hashlib,lzma,subprocess

def collect():
    subprocess.run(['clang++','-std=c++20','-O3',D/'replay.cc','-o',W/'replay'],check=True)
    known=collections.Counter()
    label=lambda r: (r['suite'],r['name'],r['sink'],r['depth'],tags(r['links']))
    for r in spec():known[label(r)]+=int(r['count'])
    agg=collections.Counter()
    with open(W/'replay.csv','w')as out:
        print('suite,name,sink,depth,mask,count,first,later,links',file=out)
        for entry in csv.DictReader(open(R/'inputs/spec17_prefix.csv')):
            case=entry['file'].split('.champsimtrace')[0]
            subset=entry['subset']
            path=R/'scratch/traces/spec17'/subset/(entry['program']+'.xz')
            assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256']
            with lzma.open(path) as f:raw=f.read(64000000)
            assert len(raw)==64000000
            text=subprocess.check_output([W/'replay','1000000'],input=raw).decode()
            for row in text.splitlines():
                s,d,m,c,a,b,l=row.split(',')
                identity=(subset,case,s,d,tags(l))
                agg[identity]+=int(c)
                assert known[identity],identity
                print(subset,case,row.rstrip(),sep=',',file=out)
            out.flush()
    assert known==agg,(len(known),len(agg),next(iter((known-agg) or (agg-known))))

def derive():
    data=list(csv.DictReader((W/'replay.csv').open()))
    print('block_flags_producers,block_ambiguous_flags,sink,cap,rows,events,forced,assignments')
    for mask in range(4):
      for sink in ('any','ea','flags'):
        for depth in (0,4):
            if mask&1 and not depth or mask&2 and sink=='ea':continue
            rows=[r for r in data if int(r['depth'])<=depth and (sink=='any' or int(r['sink'])==int(sink=='flags')) and not int(r['mask'])&mask]
            sol=solve(rows,True)
            print(mask&1,mask>>1,sink,depth,len(rows),sum(int(r['count'])for r in rows),len(sol),output(sol),sep=',',flush=True)
if __name__=='__main__':
    if 'skip' not in sys.argv:collect()
    derive()
