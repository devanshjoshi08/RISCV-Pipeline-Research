"""RV32 transfer programs. Reuse the prior linker, Unicorn and ELF checker unchanged."""
import argparse
from pathlib import Path
import sys
import subprocess as sp
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/'unseen'
sys.path.insert(0, str(PRIOR))
sys.dont_write_bytecode = True
import prepare as prior
import audit
base = prior.base
CC = prior.CC
FLAGS = prior.FLAGS
FLAGS.extend(['-I', PRIOR/'include'])
programs = dict(bitcount=('kernel','bitcount_n'), bitonic=('kernel','bitonic_a'),
                cjpeg_transupp=('sequential','cjpeg_transupp_output_data'),
                h264_dec=('sequential','h264_dec_img_mpr'),
                adpcm_dec=('sequential','adpcm_dec_result'),
                gsm_dec=('sequential','gsm_dec_pcmdata'),
                powerwindow=('app','powerwindow_PW_Control_DRV_Y'))
extra = dict(mergesort=('beebs',['support/support.h','src/mergesort/libmergesort.c']),
             khash=('plb',['ext/khash.h']))
names = [*programs, *extra]

def host(work, name, sources):
    # Keep the upstream C in separate compilation units on both targets.
    entries = [('gsm_dec_pcmdata',6400)] if name=='gsm_dec' else [
        ('powerwindow_PW_Control_DRV_Y',11),
        *[('powerwindow_PW_Control_PSG_'+s+'_Y',5) for s in ('Front','BackL','BackR')]]
    if name=='gsm_dec':
        decl='extern short gsm_dec_pcmdata[3200];\n'
    else:
        headers='tacle/bench/app/powerwindow/powerwindow_HeaderFiles'
        decl=''.join(f'#include "{headers}/powerwindow_PW_Control_{s}.h"\n'
                     for s in ('DRV','PSG_Front','PSG_BackL','PSG_BackR'))
    decl+=''.join(f'_Static_assert(sizeof({k})=={n},"unexpected output size");\n' for k,n in entries)
    write = ''.join(f'fwrite(&{k},1,{n},stdout);' for k,n in entries)
    src = work/'native.c'
    src.write_text('#include <stdio.h>\n'+decl+f'void {name}_init(void),{name}_main(void);\n'
                   f'int main(void){{{name}_init(); {name}_main(); {write} return 0;}}\n')
    for s in sources:
        flags = ['-Dlong=int'] if name=='gsm_dec' else []
        sp.run(['cc','-std=gnu11','-O1','-fwrapv','-Dmain=original_main',*flags,'-c',s,
                '-o',work/(s.stem+'.host.o')], check=True)
    exe=work/'native'
    sp.run(['cc',src,*[work/(s.stem+'.host.o') for s in sources],'-o',exe],check=True)
    data=sp.check_output([exe])
    assert len(data)==sum(n for k,n in entries)
    text=decl+'static const unsigned char expected[] = {'+','.join(map(str,data))+'};\n'
    offset=0
    for k,n in entries:
        text+=f'#define CHECK_{k} (!memcmp(&{k},expected+{offset},{n}))\n'
        offset+=n
    path=work/(name+'_input.h')
    path.write_text(text)
    return path, ' && '.join('CHECK_'+k for k,n in entries)

class Batch(prior.Batch):
    def setup(self, cache):
        prior.HERE, prior.TACLE, prior.LIBS = HERE, programs, extra
        super().setup(cache)
        prior.TACLE = {}
        (self.work/'math.h').write_text('/* No math declarations used. */\n')

    def fixture_for(self,name,scale):
        d=self.work
        inp=None
        if name=='khash':
            seq=[((i*271 ^ (i*i>>2)) % 421) for i in range(2048//scale)]
            inp=d/'khash_input.h'
            inp.write_text('static const char words[421][9]={'+','.join(f'"term{i:04d}"' for i in range(421))+
                           '};\nstatic const unsigned short ids[]={'+','.join(map(str,seq))+
                           '};\nstatic const unsigned expected[]={'+','.join(str(seq.count(i)) for i in range(421))+'};\n')
            return SimpleNamespace(symbol='counts',args=[HERE/'khash.c'],inp=inp)
        if name=='mergesort':
            symbol='array1'
            self.cmd(CC,*FLAGS,'-Dalloca=__builtin_alloca','-Dbenchmark=mergesort_main','-Ibeebs/support',
                     '-c','beebs/src/mergesort/libmergesort.c')
            objects=['libmergesort.o']
            body='extern void initialise_benchmark(void); extern int mergesort_main(void), verify_benchmark(int);\n'
            init='initialise_benchmark(); mergesort_main();'
            condition='verify_benchmark(0)==1'
        else:
            folder,symbol=programs[name]
            files=sorted((d/'tacle/bench'/folder/name).glob('*.c'))
            self.cmd(CC,*FLAGS,'-Dmain=original_main','-c',*files)
            objects=[s.stem+'.o' for s in files]
            body=f'extern void {name}_init(void), {name}_main(void); extern int {name}_return(void);\n'
            init=f'{name}_init(); {name}_main();'
            condition=f'{name}_return()=='+('1624' if name=='cjpeg_transupp' else '0')
            if name in ('gsm_dec','powerwindow'):
                inp,check=host(d,name,files)
                body+='#include <string.h>\n#include "'+inp.name+'"\n'
                condition+=' && '+check
        reset = '' if name in ('bitcount','bitonic') else 'static int repeat; if (repeat) _load(); repeat=1;'
        driver=name+'_port.c'
        (d/driver).write_text(body+f"""
extern void _load(void);
void benchmark(void) {{
    {reset}
    {init}
}}
int verify(void) {{ return {condition}; }}
""")
        return SimpleNamespace(symbol=symbol,args=[driver,*objects],inp=inp)

    def run(self,cache,chosen):
        seen = {r['program'] for s in ('workloads','holdout','extended','unseen','tc/unseen')
                for r in prior.read(prior.RSD/s/'reference.csv')}
        assert len(seen)==37 and seen.isdisjoint(names)
        assert not any(self.work.iterdir())
        self.setup(cache)
        records, attempts = [],[]
        exe=self.work/'rv32'
        audit.compile_checker(exe)
        for name in chosen:
            scale=1
            while True:
                entry=dict(program=name,divisor=scale,single='',repetitions='',instructions='',status='FAIL',error='')
                attempts.append(entry)
                try:
                    self.fixture=self.fixture_for(name,scale)
                    sym=self.fixture.symbol
                    self.build(name,1)
                    n=self.simulate(name,1,sym)[0]
                    reps=1
                    if n<350000:
                        self.build(name,2)
                        step=self.simulate(name,2,sym)[0]-n
                        assert step>0
                        reps=min(32,1+(350000-n+step-1)//step)
                    entry.update(single=n,repetitions=reps)
                    ref,m,b=self.checked(name,reps,sym)
                    entry.update(instructions=ref['instructions'])
                    if reps>1:
                        assert n+(reps-1)*step==ref['instructions']
                        assert ref['instructions']-step<350000
                        assert reps==32 or ref['instructions']>=350000
                    m.update(divisor=scale,rom_used=(self.work/(name+'.bin')).stat().st_size,
                             elf_sha256=base.digest(self.work/(name+'.elf')),
                             fixture_sha256=base.digest(self.fixture.inp) if self.fixture.inp else '')
                    row=audit.check(self.work,exe,self.work/(name+'.trace'),name,m,ref,b,None)
                    if ref['instructions']<100000:
                        entry.update(status='SHORT')
                    else:
                        records.append((ref,m,b,row))
                        entry.update(status='PASS')
                        for fn,rows in zip(('reference','manifest','branches','audit'),zip(*records)):
                            base.write_csv(self.work/(fn+'.csv'),rows)
                    break
                except Exception as exc:
                    entry['error']=str(exc)
                    if exc.args==((name,3000000),):
                        entry['status']='LIMIT'
                        if name=='khash' and scale<16:
                            scale*=2
                            continue
                    elif exc.args != (('mergesort',[0],373794),):
                        traceback.print_exc()
                    break
                finally:
                    print(entry,flush=True)
                    base.write_csv(self.work/'attempts.csv', attempts)
        assert [r['program'] for r in attempts if r['status']!='PASS']==[
            n for n in chosen if n=='mergesort']
        if 'mergesort' in chosen:
            rejected=next(r for r in attempts if r['program']=='mergesort')
            assert rejected['error']==str(('mergesort',[0],373794))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser()
    ap.add_argument('processor',type=Path)
    ap.add_argument('work',type=Path)
    ap.add_argument('--cache',type=Path)
    ap.add_argument('--only',nargs='+',choices=names)
    a=ap.parse_args()
    Batch(a.processor,a.work).run(a.cache or a.work.resolve().parent/'archives',a.only or names)
