"""Verify reserved CBP25 extensions, ignoring already inventoried members."""
from pathlib import Path
import collections,csv,hashlib,gzip,subprocess,os,argparse
from verify import rows,check,digest,ROOT
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--index',type=Path,help='raw CSV produced in scratch by cbp_extract')
    p.add_argument('--ranges',type=Path,help='matching combined range manifest')
    a=p.parse_args()
    out=ROOT/'inputs';home=ROOT/'scratch/traces'
    if bool(a.index)!=bool(a.ranges):p.error('supply both manifests or neither')
    extras=list(csv.DictReader(a.index.open())) if a.index else rows('cbp_extra_windows')
    ranges=list(csv.DictReader(a.ranges.open())) if a.ranges else rows('cbp_extra_ranges')
    def persist(name,items):
        import io
        stream=io.StringIO()
        w=csv.DictWriter(stream,fieldnames=items[0],lineterminator='\n');w.writeheader();w.writerows(items)
        dest=out/(name+'.csv')
        if dest.exists():check(dest.read_text()==stream.getvalue(),dest)
        else:dest.write_text(stream.getvalue())
    old=rows('cbp_ranges')
    check(ranges[:len(old)]==old,'changed initial ranges')
    pos=collections.defaultdict(int)
    for r in ranges:
        g,s,e=r['group'],int(r['start']),int(r['end'])
        f=home/'cbpstream'/f'{g}.{s}.{e}'
        check(s==pos[g] and f.stat().st_size==e-s and digest(f.read_bytes())==r['sha256'],f)
        pos[g]=e
    ctr=ROOT/'scratch/bin/cbp_count_extra'
    ctr.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++20',out/'cbp_count.cc','-o',ctr],check=True)
    prior={r['path']:r for r in rows('cbp_windows')}
    hashes={r['record_sha256']for r in prior.values()}
    members=collections.defaultdict(lambda:(0,0))
    added=[];same=0
    for r in extras:
        k=r['path'];g,m=r['group'],int(r['member'])
        f=home/'cbp_extra'/k
        if m<3:
            check(prior[k]['record_sha256']==r['record_sha256'],k)
            same+=1
            continue
        s,e=int(r['start_byte']),int(r['end_byte'])
        n=int(r['instructions']);i=int(r['first_instruction'])
        check(int(r['xz_prefix'])==pos[g] and members[g,m]==(s,i),k)
        raw=gzip.decompress(f.read_bytes())
        check(len(raw)==e-s and digest(raw)==r['record_sha256'] and r['record_sha256'] not in hashes,k)
        actual=list(map(int,subprocess.check_output([ctr,str(n)],input=raw).split()))
        check(actual==[n,e-s,*map(int,[r['conditional'],r['loads'],r['stores']])],k)
        hashes.add(r['record_sha256']);members[g,m]=(e,i+n);added.append(r)
    if a.index:
        print('prior hashes matched',same)
        persist('cbp_extra_ranges',ranges);persist('cbp_extra_windows',added)
    print('additional members',len(members),'windows',len(added),'macros',sum(int(r['instructions'])for r in added))
    print('by group',dict(collections.Counter(r['group'] for r in added)))
if __name__=='__main__':main()
