"""Build a single-pass SoomRV batch from pinned public inputs. No predictor execution."""
import argparse
import hashlib
import inspect
import os
import re
from pathlib import Path
import subprocess as sp
import sys
import textwrap
from types import SimpleNamespace
import corpus

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent
SHARED=HERE.parents[1]/'second'
sys.path.insert(0,str(SHARED/'newapps'))
import assemble as harness
import audit
prior=harness.prior
base=prior.base
LIMIT=6_000_000
MODULES={'smaz':'smaz.c','quadsort':'quad_impl.c','tinyregex':'re.c',
         'gifstb':'gif_impl.c','tomlc99':'toml.c','yxml':'yxml.c'}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def expand(func,env,old,new):
    # Reuse original checks, increasing the instruction bounds in memory only.
    text=textwrap.dedent(inspect.getsource(func))
    assert old in text
    scope=dict(vars(env))
    exec(text.replace(old,new),scope)
    return scope[func.__name__]

class ImageSize(Exception):
    pass

class Batch(harness.NewBatch):
    def cmd(self,*words):
        if '-T' not in words:
            return super().cmd(*words)
        result=sp.run(words,cwd=self.work,text=True,stderr=sp.PIPE)
        found=re.search(r"region .(ROM|RAM). overflowed by (\d+) bytes",result.stderr)
        if result.returncode and found:
            raise ImageSize('over_'+found[1]+'_'+found[2])
        if result.stderr:
            print(result.stderr,file=sys.stderr)
        result.check_returncode()

    simulate=expand(base.Batch.simulate,base,'count=3_000_000','count=6_100_000')

    def checked_case(self,name,out,row):
        script=textwrap.dedent(inspect.getsource(harness.NewBatch.verify_all))
        assert script.count('2000000')==1 and script.count('2_000_000')==1
        scope=dict(vars(harness))
        exec(script.replace('2000000','6000000').replace('2_000_000','6_000_000'),scope)
        return scope['verify_all'](self,name,1,out,row)

    def inputs(self,name,size,src,row):
        directory=src/name
        flags=[*prior.FLAGS,'-fno-strict-aliasing','-I',directory,'-I',HERE,
               '-I',prior.HERE/'include','-I',SHARED/'newapps/include','-include',HERE/'port.h']
        source=MODULES[name]
        module=(HERE if source.endswith('_impl.c') else directory)/source
        header,data,expected,count=corpus.generate(src,name,size)
        (self.work/'fixture.h').write_text(header)
        self.input_hash=sha(header.encode())
        row.update(units=count,input_bytes=len(data),oracle_bytes=len(expected),
                   input_sha256=sha(data),oracle_sha256=sha(expected),fixture_sha256=self.input_hash)
        objs=[]
        for i,path in enumerate([module,HERE/'port.c',harness.RSD/'holdout/ascii.c',HERE/(name+'.c')]):
            obj=f'{name}_{i}.o'
            self.cmd(prior.CC,*flags,'-c',path,'-o',obj)
            objs.append(obj)
        self.fixture=SimpleNamespace(symbol='answer',args=objs)
    def prepare(self,src):
        self.setup(src)
        ref=SHARED/'inputs/reference.c'
        sizing=self.work/'size_ref.c'
        marker='assert(++n <= limit'
        body=ref.read_text()
        assert body.count(marker)==1
        sizing.write_text(body.replace(marker,'if (n == limit) return 42;\n        '+marker))
        for source,name in ((ref,'ref'),(sizing,'size_ref')):
            self.cmd(os.getenv('CC','cc'),'-O2','-std=c11','-Wall','-Wextra','-Werror',source,'-o',name)
    def cases(self,names,src,out,size_only):
        self.prepare(src)
        records,attempts,elf=[],[],[]
        for name in names:
            for size in corpus.SIZES[name]:
                row=dict(program=name,requested=size,status='',units='',input_bytes='',oracle_bytes='',
                         instructions='',body='',body_cond='',body_sites='',fault_symbol='',clean_a0='',
                         fault_a0='',ram_static='',rom_used='',input_sha256='',oracle_sha256='',fixture_sha256='')
                attempts.append(row)
                print(name,size,flush=True)
                self.inputs(name,size,src,row)
                try:
                    self.build(name,1)
                except ImageSize as limit:
                    row['status']=str(limit)
                    print('size',limit,flush=True)
                    continue
                row.update(ram_static=audit.check_elf(self.work,name)-0x80000000,
                           rom_used=(self.work/(name+'.bin')).stat().st_size+4096)
                result=sp.run([self.work/'size_ref',self.work/(name+'.rom'),os.devnull,str(LIMIT)],
                              text=True,stdout=sp.PIPE)
                if result.returncode==42:
                    row['status']='over_6M'
                    continue
                result.check_returncode()
                n=int(result.stdout.splitlines()[1].split()[0])
                row.update(instructions=n,status='sized')
                print(name,n,'instructions',row['rom_used'],'ROM',row['ram_static'],'RAM',flush=True)
                if size_only: break
                rec=self.checked_case(name,out,row)
                rec['group']='crossapps'
                records.append(rec)
                elf.append(dict(program=name,elf_sha256=base.digest(self.work/(name+'.elf'))))
                row['status']='pass'
                print(name,'passed output checks',flush=True)
                break
            else:
                raise RuntimeError(name+' exceeded all sizes')
            base.write_csv(out/'attempts.csv',attempts)
        if size_only: return
        base.write_csv(out/'manifest.csv',records)
        base.write_csv(out/'elf.csv',elf)
        evidence=harness.replay(out,Path(harness.unicorn.__file__).resolve().parent,names)
        (out/'unicorn.csv').write_bytes(evidence)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('processor',type=Path)
    ap.add_argument('root',type=Path)
    ap.add_argument('--only',nargs='+',choices=list(corpus.SIZES))
    ap.add_argument('--size-only',action='store_true')
    ap.add_argument('--cache',type=Path)
    args=ap.parse_args()
    root=args.root.resolve()
    names=args.only or list(corpus.SIZES)
    assert len(set(names))==len(names)
    source=args.cache.resolve() if args.cache else root/'src'
    harness.HERE=HERE
    harness.source_cache(source)
    prior.fetch=lambda cache,work:None
    out=root/'batch'
    out.mkdir(parents=True)
    Batch(args.processor,root/'work').cases(names,source,out,args.size_only)
if __name__=='__main__':
    main()
