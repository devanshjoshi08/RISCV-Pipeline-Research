"""Build new independent fixtures, measure functional lengths, verify traces. No predictor."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess as sp
import sys
from types import SimpleNamespace

if not __debug__:
    raise RuntimeError('Enable assertions')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RSD = HERE.parents[2]
sys.path.insert(0, str(RSD/'tc/unseen'))
sys.path.insert(0, str(HERE.parent/'inputs'))
import prepare as prior
import audit
import unicorn
from verify import replay
import data

digest = prior.base.digest
EXTRA = {'heatshrink': ['-DHEATSHRINK_DYNAMIC_ALLOC=0'], 'cmp': ['-DCMP_NO_FLOAT']}
TACLE = dict(fft='fft_input_data', iir='iir_wi', filterbank='filterbank_return_value')
PROGRAMS = list(data.SIZES)+list(TACLE)


def source_cache(cache):
    for row in prior.read(HERE/'sources.csv'):
        name, repo, rev, path, sha = row.values()
        p = cache/name/Path(path).name
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            raw = sp.check_output(['curl','--retry','3','-fsSL',
                                   f'https://raw.githubusercontent.com/{repo}/{rev}/{path}'])
            p.write_bytes(raw)
        assert digest(p) == sha, p


def dsp(name):
    prefix = ''
    check = f'{name}_return()==0'
    if name == 'iir':
        # Four initially zero biquads with b0=7 yield w=(1,7,49,343).
        prefix = 'extern volatile float iir_wi[8];\n'
        check = '''iir_return()==400 && iir_wi[0]==1 && iir_wi[1]==0 &&
                   iir_wi[2]==7 && iir_wi[3]==0 && iir_wi[4]==49 &&
                   iir_wi[5]==0 && iir_wi[6]==343 && iir_wi[7]==0'''
    return prefix+f'''extern void {name}_init(void), {name}_main(void);
extern int {name}_return(void);
void benchmark(void) {{ {name}_init(); {name}_main(); }}
int verify(void) {{ return {check}; }}
'''


class NewBatch(prior.Batch):
    def inputs(self, name, divisor, src):
        directory = src/name
        flags = [*prior.FLAGS,'-I',prior.HERE/'include','-I',HERE/'include','-I',directory,
                 '-include',HERE/'compat.h',*EXTRA.get(name,[])]
        sources = [directory/Path(r['path']).name for r in prior.read(HERE/'sources.csv')
                   if r['program']==name and r['path'].endswith('.c')]
        support = []
        for i, source in enumerate(sources):
            obj = f'{name}_{i}.o'
            self.cmd(prior.CC, *flags, '-Dmain=original_main', '-c',source,'-o',obj)
            support.append(obj)
        driver = self.work/'task.c'
        if name in TACLE:
            driver.write_text(dsp(name))
            self.input_hash = digest(driver)
        else:
            generated = self.work/'fixture.h'
            generated.write_text(data.generate(name,divisor))
            self.input_hash = digest(generated)
            shutil.copyfile(HERE/(name+'.c'),driver)
            for path in (HERE/'decimal.c', RSD/'holdout/ascii.c'):
                self.cmd(prior.CC,*flags,'-c',path)
                support.append(path.stem+'.o')
        self.cmd(prior.CC,*flags,'-c',driver,'-o','task.o')
        self.fixture = SimpleNamespace(symbol=TACLE.get(name,'answer'),args=['task.o',*support])

    def test_length(self, name, reps):
        self.build(name,reps)
        cmd = [self.work/'size_ref',self.work/(name+'.rom'),os.devnull,'2000000']
        result = sp.run(cmd, text=True, stdout=sp.PIPE)
        if result.returncode == 42:
            return None
        result.check_returncode()
        return int(result.stdout.splitlines()[1].split()[0])

    def verify_all(self, name, reps, out, row):
        symbol = self.fixture.symbol
        clean = self.simulate(name, reps, symbol)
        fault = self.simulate(name, reps, symbol, True)
        assert clean[2:] == fault[2:] and fault[1][10] == 0
        row.update(body=clean[2],body_cond=clean[3],body_sites=clean[4],
                   fault_symbol=symbol,clean_a0=f'{clean[1][10]:08x}',fault_a0=f'{fault[1][10]:08x}',
                   fixture_sha256=self.input_hash,rom_used=(self.work/(name+'.bin')).stat().st_size+4096,
                   ram_static=audit.check_elf(self.work,name)-0x80000000)
        cmd = [self.work/'ref',self.work/(name+'.rom'),self.work/(name+'.trace'),'2000000']
        regs, cnt = sp.check_output(cmd,text=True).splitlines()
        n, cond, jal, jalr, unknown = map(int,cnt.split())
        assert n == clean[0]-2 == row['instructions'] and 200000 <= n <= 2_000_000
        assert [int(r,16) for r in regs.split()] == clean[1]
        assert (self.work/(name+'.trace')).stat().st_size == 24*n
        assert not unknown, (name, 'uninitialized byte reads', unknown)
        (self.work/(name+'.regs')).write_text(' '.join(regs.split())+'\n')
        manifest = dict(program=name,group='newapps',instructions=n,conditional=cond,
                        jal_before_goal=jal,jalr_before_goal=jalr,traps=0,never_written_bytes_read=unknown)
        for ext in ['hex','rom','trace','regs']:
            path = self.work/(name+'.'+ext)
            shutil.copyfile(path,out/path.name)
            manifest[ext+'_sha256'] = digest(path)
        return manifest

    def run_cases(self, names, src, out):
        self.setup(src)
        # Efficient sizing only. The full reference used for final traces is unchanged.
        ref = HERE.parent/'inputs'/'reference.c'
        sizing = self.work/'size_ref.c'
        marker = 'assert(++n <= limit'
        body = ref.read_text()
        assert body.count(marker)==1
        sizing.write_text(body.replace(marker, 'if (n == limit) return 42;\n        '+marker))
        for source, name in ((ref,'ref'), (sizing,'size_ref')):
            self.cmd(os.getenv('CC','cc'),'-O2','-std=c11','-Wall','-Wextra','-Werror',source,'-o',name)
        manifests, attempts = [], []
        for name in names:
            divisor = 1
            while True:
                row = dict(program=name,divisor=divisor,status='running',single='',repetitions='',
                           instructions='',body='',body_cond='',body_sites='',fault_symbol='',
                           clean_a0='',fault_a0='',fixture_sha256='',rom_used='',ram_static='')
                attempts.append(row)
                print(name,divisor,flush=True)
                self.inputs(name,divisor,src)
                base = self.test_length(name,1)
                if base is None:
                    row['status'] = 'over_2M'
                    if name in TACLE: break
                    divisor *= 2
                    continue
                n = base
                row['single'] = base
                reps = 1
                if base < 300000:
                    two = self.test_length(name,2)
                    assert two and two > base
                    reps = min(128,1+(300000-base+two-base-1)//(two-base))
                    n = self.test_length(name,reps)
                    assert n == base + (reps-1)*(two-base)
                row.update(repetitions=reps,instructions=n)
                if n < 200000:
                    row['status']='under_200k'
                    break
                manifests.append(self.verify_all(name,reps,out,row))
                row['status'] = 'pass'
                print(name,n,'verified',flush=True)
                break
        prior.base.write_csv(out/'attempts.csv', attempts)
        if manifests:
            prior.base.write_csv(out/'manifest.csv', manifests)
            evidence = replay(out,Path(unicorn.__file__).resolve().parent,[r['program'] for r in manifests])
            (out/'unicorn.csv').write_bytes(evidence)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('processor', type=Path)
    ap.add_argument('root', type=Path)
    ap.add_argument('--only', nargs='+', choices=PROGRAMS)
    args = ap.parse_args()
    root = args.root.resolve()
    src, out, work = root/'src', root/'batch', root/'work'
    names = args.only or PROGRAMS
    assert len(names)==len(set(names))
    assert set(PROGRAMS).isdisjoint(audit.table(HERE.parent/'inputs'/'manifest.csv'))
    source_cache(src)
    prior.fetch = lambda cache, work: None  # already fetched and hash checked only the required files
    assert set(PROGRAMS).isdisjoint(prior.TACLE)
    out.mkdir()
    assert not work.exists()
    batch = NewBatch(args.processor,work)
    batch.run_cases(names,src,out)


if __name__=='__main__':
    main()
