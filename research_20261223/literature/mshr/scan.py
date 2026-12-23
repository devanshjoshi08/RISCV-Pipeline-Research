#!/usr/bin/env python3
"""Instrument a temporary copy of the existing simulator without touching its source."""
import argparse, csv, hashlib, os, pathlib, subprocess, tempfile
P = pathlib.Path
here = P(__file__).resolve().parent
base = here.parent.parent
src = base / 'interactions'
frozen = src/'pre_sector_fill26.hh'
traces = base / 'scratch' / 'traces'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def instrument():
    assert digest(frozen)=='a9fe9d82304c0785cf0ec9827c049dfe56b3d7600995d0e1077b46e6d8d04ee9'
    text = frozen.read_text()
    for before,after in [
            ('#include "issue26.hh"','#include "gate.hh"\n#include "issue26.hh"'),
            ('    Counters stats;','    Counters stats; Gate gate;'),
            ('inflight.erase(it);','gate.finish(line);inflight.erase(it);'),
            ('arrivals[when%Q].push_back(line);','gate.start(line,roi);arrivals[when%Q].push_back(line);'),
            ('if(inflight.size()<c.mshrs||!additional(x))miss(x,n,true,0);',
             'if(!additional(x)||(inflight.size()<c.mshrs && gate.room(x,x,[](U){return true;})))miss(x,n,true,0);else if(n>=c.warm)gate.loss++;'),
            ('v.waiting=hi-lo+1;',
             'if(!gate.room(lo,hi,[&](U line){return additional(line);})){if(roi)stats.blocked++;return false;} v.waiting=hi-lo+1;'),
            ('            ++tick;','            if(head>=c.warm)gate.sample(inflight.size());++tick;')]:
        assert text.count(before)==1,before
        text=text.replace(before,after)
    return text

def jobs(a):
    m='Graph_prefix.csv' if a.family=='Graph' else 'spec17_prefix.csv'
    with (base/'inputs'/m).open() as f:
        for r in csv.DictReader(f):
            if a.family=='Graph':
                p=traces/'Graph'/r['path'];name=r['name']
            else:
                if r['subset']!=a.family:continue
                p=traces/'spec17'/a.family/(r['program']+'.xz');name=r['file'].split('.champsimtrace.')[0]
            if a.match and not any(x in name for x in a.match):continue
            assert digest(p)==r['sha256'],p
            yield p,name

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('family',choices=['spec','late','regions','Graph'])
    ap.add_argument('out')
    ap.add_argument('--match',nargs='+')
    ap.add_argument('--total',type=int,default=450000)
    ap.add_argument('--warm',type=int,default=100000)
    ap.add_argument('--rfo',type=int,default=0)
    ap.add_argument('--dram',type=int,default=180)
    ap.add_argument('--rob',type=int,default=320)
    a=ap.parse_args()
    with tempfile.TemporaryDirectory(dir=here) as temp:
        d=P(temp)
        (d/'hooked.hh').write_text(instrument())
        (d/'reference.hh').write_text(frozen.read_text().replace('namespace fill {','namespace reference {'))
        cbp=P(os.environ.get('CBP','/tmp/rsd-e18/cbp'))
        pkgs=[P(os.environ.get(x.upper(),'/opt/homebrew/opt/'+x)) for x in ('xz','zstd')]
        subprocess.run(['clang++','-std=c++20','-O3','-fwrapv','-Wall',*['-I'+str(p) for p in [d,here,src,cbp,*[p/'include' for p in pkgs]]],
            *['-L'+str(p/'lib') for p in pkgs],str(here/'main.cc'),'-llzma','-lzstd','-lz','-o',str(d/'scan')],check=True)
        header=None
        with (d/'file.csv').open('w') as out:
            for p,name in jobs(a):
                cmd=[d/'scan',p,name,*map(str,(a.total,a.warm,a.rfo,a.dram,a.rob))]
                s=subprocess.check_output(cmd,text=True)
                if os.environ.get('CHECK'):
                    ref=subprocess.check_output(cmd,text=True,env=dict(os.environ,MSHR_REFERENCE='1'))
                    row=next(csv.DictReader(s.splitlines()))
                    assert row['mode']=='fixed16' and int(row['cycles'])==int(ref),name
                h,body=s.split('\n',1)
                if not header:header=h;print(h,file=out)
                assert h==header and body.strip()
                out.write(body)
        assert header
        (d/'file.csv').replace(here/a.out)
if __name__=='__main__': main()
