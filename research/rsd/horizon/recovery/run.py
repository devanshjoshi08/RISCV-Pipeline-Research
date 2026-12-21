"""Read-only C++ observer relink. No RTL changes or Verilator generation."""
import csv,hashlib,sys,subprocess,tarfile,tempfile
from pathlib import Path
assert __debug__
here=Path(__file__).resolve().parent
root=here.parents[1]
def digest(data):return hashlib.sha256(data).hexdigest()
def build(build_dir,work):
    o=build_dir/'obj_dir'
    expected={
        'ROB':'1f7943a9ba75cdf8687e721bb09b5eb41c31f559d9aecdce7a01803b4b21c899',
        'Rename':'21f8c620d9cb7716f8816697c3ab43ea835d8ea0f3fe260b5fcb24f82c7409e7',
        'TagBuffer':'23c493fb700a3eea3fdef44bd74e76b3f7254d5b4703d19b31be97c9bb8a0b26',
        'Core':'5094cd8b29d60c2150d9b17d10a77c4f5cec1cc3188ee6db39ea94a39c28cfa0',
        'Include':'521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6',
        'BranchSelector':'5ac9db64437604f46af2c96c5138662f0dcbb9eb9dc479f61f9b271051545c1a'
    }
    for name,h in expected.items():
        assert digest((build_dir/'src'/(name+'.sv')).read_bytes())==h,name
    src=(build_dir/'sim/study.cpp').read_text()
    assert digest(src.encode())=='18e6634df3a1dcac3bc255ae10a0ade7a535cc497c8c13ffc81fccc3894c8fb7'
    src='#include "sample.hpp"\n'+src.replace('cycles++;tick();','''cycles++;tick();
        if(at<events.size())recovery::sample(dut.get());
        if((cycles%20000)==0)usleep(50000);''').replace('dut->final();','recovery::finish(redir,memory,trap);dut->final();')
    (work/'sample.cpp').write_text(src)
    ver=Path((o/'VTop.mk').read_text().split('VERILATOR_ROOT = ',1)[1].splitlines()[0])/'include'
    cmd=['c++','-O1','-std=c++17','-I',here,'-I',o,'-I',ver,'-I',ver/'vltstd',
         work/'sample.cpp',o/'verilated.o',o/'verilated_dpi.o',o/'verilated_threads.o',
         o/'VTop__ALL.a','-pthread','-o',work/'driver']
    if sys.platform=="darwin":cmd.append("-Wl,-U,__Z15vl_time_stamp64v,-U,__Z13sc_time_stampv,-U,_vlog_startup_routines")
    subprocess.run(cmd,check=True,cwd=work)
    return work/'driver'
fields='redirects memory ordering conditional replaced replay exposed episodes post missing stable strict all_four'.split()
def main(vtop,new,final):
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        cmd=build(vtop,Path(tmp))
        out=csv.writer(sys.stdout,lineterminator='\n')
        out.writerow(['group','program','cycles','retired','cond','errors',*fields])
        for g,d,images in [('new9','newapps',new),('eight','finalapps',final)]:
            with tarfile.open(root/'tc/second'/('validation' if g=='new9' else 'blind')/'guard.tar.xz')as a:
                refs={f.name:a.extractfile(f).read() for f in a if f.name.endswith('_exit.log')}
            for rec in csv.DictReader((root/'tc/second'/d/'manifest.csv').open()):
                p=rec['program']
                for ext in ('trace','hex'):
                    assert digest((images/(p+'.'+ext)).read_bytes())==rec[ext+'_sha256']
                result=subprocess.check_output([cmd,images/(p+'.trace'),'+ROM='+str(images/(p+'.hex')),
                     '+loop_rule=1','+window=0'],cwd=tmp,timeout=120)
                rows=result.splitlines(keepends=True)
                stats,=[x for x in rows if x.startswith(b'RECOVERY ')]
                rows.remove(stats)
                rows.remove(b'QUANT 0\n')
                rows.remove(b'WINDOW 0\n')
                baseline=refs.pop(p+'_exit.log')
                assert b''.join(rows)==baseline,p
                nums=list(map(int,stats.split()[1:]))
                obs=dict(k.split('=') for k in rows[-1].decode().split()[1:])
                assert len(nums)==len(fields)
                out.writerow([g,p,*[obs[k] for k in ['cycles','retired','cond','errors']],*nums])
                sys.stdout.flush()
            assert not refs
if __name__=='__main__':main(*(Path(p).resolve() for p in sys.argv[1:]))
