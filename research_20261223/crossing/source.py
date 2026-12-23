"""Build in separate translation units, save assembly and timings for review."""
from pathlib import Path
import os, subprocess as sp,sys
D=Path(__file__).resolve().parent
S=D.parent/'scratch/crossing'
S.mkdir(exist_ok=True,parents=True)
CXX=os.getenv('CXX','clang++')
def main(seed,save=True):
    flags=[CXX,'-std=c++20','-O3','-mcpu=native']
    print(sp.check_output([CXX,'--version'],text=True))
    for i,k in enumerate(['normal','serial']):
        ff=flags+([] if i==0 else ['-fno-unroll-loops'])
        print(' '.join(ff))
        sp.run([*ff,'-S',D/'source.cc','-o',S/(k+'.s')],check=True)
        sp.run([*ff,D/'source.cc',D/'bench.cc','-o',S/k],check=True)
        asm=(S/(k+'.s')).read_text()
        for d in [1,5]:
            for m in range(4):
                b=asm.split('_loop%d%d:'%(d,m))[1].split('.cfi_endproc')[0]
                print(d,m,*[op+'='+str(b.count('\t'+op+'\t')) for op in ['str','ldr','mul','b.ne','csel','csinc']])
        with (D/f'{k}{seed}.csv').open('w')as f:sp.run([S/k,str(seed)],stdout=f,check=True)
        if save:(D/(k+'.s')).write_text(asm)
if __name__=='__main__':main(int(sys.argv[1]),len(sys.argv)>2)
