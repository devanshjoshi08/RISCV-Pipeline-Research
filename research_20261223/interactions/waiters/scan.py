import csv,hashlib,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent
sys.path.insert(0,str(src/'splitfill'))
from run import inputs
def patch(name,digest,ops):
    text=(src/(name+'.hh')).read_text()
    assert hashlib.sha256(text.encode()).hexdigest()==digest
    for before,after in ops:
        assert text.count(before)==1,before
        text=text.replace(before,after)
    (here/(name+'.tmp')).write_text(text)
def build():
    patch('issue26','96174afe9c97b2cef4836677d89d739be666707ae6f98e1b06883cf733aad1aa',[
        ('#include "link26.hh"','#include "link26.hh"\n#include "aliases/gpr.hh"'),
        ('int src[4]={-1,-1,-1,-1};','int src[32];'),
        ('int reg[256];std::fill_n(reg,256,-1);','int reg[256][8];for(auto &row:reg)std::fill_n(row,8,-1);'),
        ('''for(int k=0;k<4;k++)if(r.src[k]&&r.src[k]!=26)o.src[k]=reg[r.src[k]];
            for(auto x:r.dst)if(x&&x!=26&&!(stack&&x==6))reg[x]=n;''',
         '''std::fill_n(o.src,32,-1);
            int count=0;
            for(auto x:r.src)if(x&&x!=26){
                auto s=pin_alias::id(x);
                for(int k=0;k<8;k++)if((s.reads>>k)&1){
                    int z=reg[s.parent][k];
                    if(z>=0&&std::find(o.src,o.src+count,z)==o.src+count)o.src[count++]=z;
                }
            }
            for(auto x:r.dst)if(x&&x!=26&&!(stack&&x==6)){
                auto s=pin_alias::id(x);
                for(int k=0;k<8;k++)if((s.writes>>k)&1)reg[s.parent][k]=n;
            }''')])
    patch('fill26','182ed1c40a317c16f596934cc4d4eab525f0bfa884460039ecc20090435dafef',[
        ('#include "issue26.hh"','#include "issue26.tmp"\n#include "probe.hh"'),
        ('struct Kernel {','struct Kernel {\n    audit::Events* log=nullptr;'),
        ('l1.access(line);l2.access(line);llc.access(line);','if(log)log->install(line,tick,r.init);\n        l1.access(line);l2.access(line);llc.access(line);'),
        ('if(l1.hit(line)){','if(l1.hit(line)){\n            if(log)log->use(line,n,write,tick);'),
        ('auto it=inflight.find(line);\n        if(it==inflight.end()){','if(log)log->pending(line,h.q[h.ops[n].first].pc,bytes,write,n,tick);\n        auto it=inflight.find(line);\n        if(it==inflight.end()){')])
    exe=here/'probe.tmp'
    subprocess.run(['clang++','-std=c++20','-O3','-fwrapv','-Wall','-Wno-sign-compare','-Wno-unused-variable','-Wno-unused-but-set-variable','-I'+str(src),'-I/tmp/rsd-e18/cbp','-I/opt/homebrew/opt/zstd/include','-I/opt/homebrew/opt/xz/include',here/'probe.cc','-L/opt/homebrew/opt/zstd/lib','-L/opt/homebrew/opt/xz/lib','-llzma','-lzstd','-o',exe],check=True)
    return exe
def run(suites):
    exe=build()
    for suite in suites:
        dest=here/(suite+'.csv');tmp=dest.with_suffix('.tmp')
        with tmp.open('w')as f:
            header=None
            for p,name,typ,n,w in inputs(suite):
                assert typ=='v2'
                out=subprocess.check_output([exe,p,name,n,w],text=True)
                h,body=out.split('\n',1)
                if header is None:print(h,file=f);header=h
                assert h==header and body.strip()
                f.write(body);f.flush()
        tmp.replace(dest);print(dest.name,flush=True)
if __name__=='__main__':run(sys.argv[1:])
