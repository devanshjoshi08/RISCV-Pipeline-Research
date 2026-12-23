from pathlib import Path
import subprocess,os
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('work/confidence.cc').read_text()
src=src.replace('EXIT=D==576?25:19','EXIT=D==576?29:23').replace('_early_2','_late_2').replace('z[5]','z[1]').replace('l=1;l<5','l=1;l<1').replace('d=1;d<5','d=1;d<1')
p=Path('work/late.cc');p.write_text(src)
for name,inc in [('smol','../select'),('qwen','../select/cache/qbuild')]:
 subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-Wno-deprecated-declarations','-I../../audit','-I'+inc,str(p),'-framework','Accelerate','-o','work/late'],check=True)
 with open(name+'_late.tmp','w')as f:subprocess.run(['../routing/work/late'],check=True,cwd='../select',stdout=f)
 Path(name+'_late.tmp').replace(name+'_late.csv')
