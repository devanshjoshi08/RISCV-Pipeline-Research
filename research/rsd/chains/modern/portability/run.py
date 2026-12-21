"""Check only a_int. The already built simulator archive remains uninstrumented."""
from pathlib import Path
import sys, subprocess, hashlib, os, csv, gzip, re
from patch import stage

assert __debug__
here=Path(__file__).resolve().parent
src,trace,out=[Path(p).resolve() for p in sys.argv[1:]]
out.mkdir()
lib=src/'lib/libcbp.a'
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
print('compiler',subprocess.check_output(['c++','--version'],text=True).splitlines()[:2])
for f in [lib,src/'idioms/perceptron.h',src/'cbp2016_tage_sc_l.h']:
    print(f.name,sha(f))
assert hashlib.sha256(gzip.decompress(trace.read_bytes())).hexdigest()=='1db048160d09e1c4e3a68701599b84a27fe1fdff4bb58711244aebd58bd69988'
ref=next(r for r in csv.DictReader((here.parent/'runs.csv').open()) if r['window']=='a_int' and r['policy']=='both')
for mode in ['native','count','modulo','zero']:
    work=out/mode
    stage(src,work,mode)
    args=['c++','-O3','-std=c++17','-DNDEBUG','-DNO_IDIOT','-gline-tables-only',
          '-fsanitize=shift','-fsanitize-recover=shift' if mode in ('native','count') else '-fno-sanitize-recover=shift',
          '-I',str(src),'cond_branch_predictor_interface.cc',*sorted((work/'idioms').glob('[a-z]*.cc')),
          lib,'-lz','-o','test']
    with (work/'compile.log').open('wb') as f:
        subprocess.run(args,cwd=work,env=dict(os.environ,TMPDIR=str(out)),stdout=f,stderr=subprocess.STDOUT,check=True)
    with (work/'sim.log').open('wb') as f:
        subprocess.run([work/'test','-E','400000',trace],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
    log=(work/'sim.log').read_text()
    report=[v for v in log.splitlines() if 'runtime error:' in v]
    code=sha(work/'timing.bin')
    rows=log.split('EPOCH       Instr')[1].splitlines()[1:8]
    cycles,conds,errors,wp=[sum(int(r.split()[i]) for r in rows[1:]) for i in [2,4,5,10]]
    assert sum(int(r.split()[1]) for r in rows)==2400000 and conds==int(ref['conditional'])
    print(mode,code,cycles,conds,errors,wp,len(report),flush=True)
    for s in report:print(s)
    if mode=='native':
        assert code==ref['sha256'] and len(report)==3
        assert all(any(v in item for item in report) for v in ['perceptron.h:359:', 'perceptron.h:362:', 'cbp2016_tage_sc_l.h:828:'])
    elif mode=='count':
        assert code==ref['sha256']
        def parse(prefix):
            return {int(k):int(v) for k,v in re.findall('^'+prefix+r' (\d+) (\d+)$',log,re.M)}
        acy,tage=parse('ACY'),parse('TAGE')
        assert len(acy)==40 and sum(acy.values())==sum(int(r.split()[4]) for r in rows)
        assert set(tage)==set(range(1,49,2)) and len(set(tage.values()))==1
        print('Acyclic total',sum(acy.values()),'index 31',acy[31],'index >=32',sum(acy[j] for j in range(32,40)))
        print('Acyclic 32-39',[acy[i] for i in range(32,40)])
        print('TAGE bank, exponent, count',[(i,abs(10-i)+1,n) for i,n in tage.items() if abs(10-i)+1>=32])
    else:assert not report
