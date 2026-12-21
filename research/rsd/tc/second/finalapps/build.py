"""Build all frozen finalapps inputs. Reuse newapps runners without modifying them."""
from pathlib import Path
import argparse
import os
import sys
from types import SimpleNamespace
import vectors

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'newapps'
sys.path.insert(0,str(OLD))
import assemble as harness
import audit

base=harness.prior.base
prior=harness.prior
if not __debug__:
    raise RuntimeError('Enable assertions')
PROGRAMS=list(vectors.SIZES)
TARGET=500000

class Batch(harness.NewBatch):
    def inputs(self,name,divisor,src):
        directory=src/name
        flags=[*prior.FLAGS,'-I',prior.HERE/'include','-I',OLD/'include','-I',HERE,
               '-I',directory,'-include',HERE/'port.h']
        if name=='fastlz':
            flags.append('-DFASTLZ_USE_MEMMOVE=0')
        sources=[directory/Path(r['path']).name for r in prior.read(HERE/'sources.csv')
                 if r['program']==name and r['path'].endswith('.c') and name!='fannkuch']
        if name in ('optparse','rectpack'):
            sources.append(HERE/(name+'_impl.c'))
        generated=self.work/'fixture.h'
        generated.write_text(vectors.generate(name,divisor))
        self.input_hash=base.digest(generated)
        objs=[]
        for i,source in enumerate([*sources,HERE/(name+'_driver.c')]):
            obj=f'{name}_{i}.o'
            self.cmd(prior.CC,*flags,'-Dmain=source_main','-c',source,'-o',obj)
            objs.append(obj)
        self.fixture=SimpleNamespace(symbol='answer',args=objs)

    def run_cases(self,names,src,out):
        self.setup(src)
        ref=HERE.parent/'inputs/reference.c'
        sizing=self.work/'size_ref.c'
        marker='assert(++n <= limit'
        body=ref.read_text()
        assert body.count(marker)==1
        sizing.write_text(body.replace(marker,'if (n == limit) return 42;\n        '+marker))
        for source,name in ((ref,'ref'),(sizing,'size_ref')):
            self.cmd(os.getenv('CC','cc'),'-O2','-std=c11','-Wall','-Wextra','-Werror',source,'-o',name)
        manifests,attempts=[],[]
        for name in names:
            for divisor in [1,2,4,8,16]:
                row=dict(program=name,divisor=divisor,status='running',single='',repetitions='',
                    instructions='',body='',body_cond='',body_sites='',fault_symbol='',
                    clean_a0='',fault_a0='',fixture_sha256='',rom_used='',ram_static='')
                attempts.append(row)
                print(name,divisor,flush=True)
                self.inputs(name,divisor,src)
                n=single=self.test_length(name,1)
                if n is None:
                    row['status']='over_2M'
                    if name=='sieve' or (name=='fannkuch' and divisor>1): break
                    continue
                print('single',single,flush=True)
                row['single']=single
                reps=1
                if n<TARGET:
                    two=self.test_length(name,2)
                    assert two and two>single
                    per=two-single
                    reps=min(128,1+(TARGET-single+per-1)//per)
                    n=self.test_length(name,reps)
                    assert n==single+per*(reps-1)
                row.update(repetitions=reps,instructions=n)
                if n<TARGET:
                    row['status']='under_500k'
                    break
                record=self.verify_all(name,reps,out,row)
                record['group']='finalapps'
                manifests.append(record)
                row['status']='pass'
                print(name,n,'verified',flush=True)
                break
        base.write_csv(out/'attempts.csv',attempts)
        base.write_csv(out/'manifest.csv',manifests)
        evidence=harness.replay(out,Path(harness.unicorn.__file__).resolve().parent,[r['program'] for r in manifests])
        (out/'unicorn.csv').write_bytes(evidence)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('processor',type=Path)
    ap.add_argument('root',type=Path)
    ap.add_argument('--only',nargs='+',choices=PROGRAMS)
    args=ap.parse_args()
    root=args.root.resolve()
    src,out,work=root/'src',root/'batch',root/'work'
    names=args.only or PROGRAMS
    assert len(names)==len(set(names))
    previous=set(audit.table(OLD/'manifest.csv'))|set(audit.table(HERE.parent/'inputs/manifest.csv'))
    assert len(previous)==54 and previous.isdisjoint(PROGRAMS) and set(PROGRAMS).isdisjoint(prior.TACLE)
    harness.HERE=HERE
    harness.source_cache(src)
    prior.fetch=lambda cache,work: None
    assert not work.exists()
    out.mkdir()
    Batch(args.processor,work).run_cases(names,src,out)
if __name__=='__main__':main()
