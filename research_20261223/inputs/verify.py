"""Offline integrity checks. Uses public range and record hashes, not temporary cache names."""
from pathlib import Path
import csv,gzip,hashlib,sys,collections
from get_server import ROOT
def digest(data):return hashlib.sha256(data).hexdigest()
def check(ok,name):
    if not ok:raise RuntimeError(name)
def rows(name):
    with (ROOT/'inputs'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def validate():
    home=ROOT/'scratch/traces'
    for k,dir_ in [('spec26_prefix','spec26'),('spec26_phase2','spec26_phase2'),('spec26_compilers','spec26_long'),('server_prefix','server'),('server_long','server_long'),('gtrace_v2_prefix','gtrace_v2'),('gtrace_last','gtrace_last'),('Graph_prefix','Graph')]:
        items=rows(k)
        check(len(items)>0,k)
        for r in items:
            f=home/dir_/r['path']
            check(f.stat().st_size==int(r['end'])-int(r['start']) and digest(f.read_bytes())==r['sha256'],f)
        print(k,len(items))
    names=set()
    for r in rows('spec17_prefix'):
        f=home/'spec17'/r['subset']/(r['program']+'.xz')
        check(f.stat().st_size==int(r['bytes']) and digest(f.read_bytes())==r['sha256'] and r['file'] not in names,f)
        names.add(r['file'])
    print('SPEC17',len(names))
    pos=collections.defaultdict(int)
    for r in rows('cbp_ranges'):
        k,s,e=r['group'],int(r['start']),int(r['end'])
        p=home/'cbpstream'/f'{k}.{s}.{e}'
        check(pos[k]==s and p.stat().st_size==e-s and digest(p.read_bytes())==r['sha256'],p);pos[k]=e
    endpoints=collections.defaultdict(lambda:(0,0))
    seen=set();counts=0
    for r in rows('cbp_windows'):
        g,m=r['group'],r['member']
        p=home/'cbp'/r['path'];raw=gzip.decompress(p.read_bytes())
        start=int(r['start_byte']);end=int(r['end_byte'])
        off=int(r['first_instruction']);n=int(r['instructions'])
        check(int(r['xz_prefix'])==pos[g],g)
        check((start,off)==endpoints[(g,m)],p)
        check(len(raw)==end-start and digest(raw)==r['record_sha256'] and r['record_sha256'] not in seen,p)
        # gzip's container bytes vary by zlib implementation. Compare raw SHA, always.
        seen.add(r['record_sha256']);counts+=n
        endpoints[(g,m)]=(end,off+n)
    print('CBP25',len(pos),'groups',sum(pos.values()),'source bytes',len(endpoints),'members',len(seen),'windows',counts,'macros')
if __name__=='__main__':validate()
