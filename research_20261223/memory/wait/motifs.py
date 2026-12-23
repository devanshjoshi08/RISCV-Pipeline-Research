from pathlib import Path
import sys,subprocess,hashlib,csv,os
here=Path(__file__).resolve().parents[1]
root=here.parent
home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I../branches','-I../frontier/cross/.stage','wait/motifs.cpp','-L'+home+'/lib','-llzma','-lzstd','-lz','-o','.build/motifs'],check=True,cwd=here)
print('case,first,second,load,pcA,pcB,pcL,span,gap,late,look,active,otherWidth,exact,rmw,cross,branches,calls,stores,loads,base,sp,regularA,regularB,gprIn,gprOut,vecOut,firstSame,secondSame,opsA,opsB,opsL'+(',lengthB,valid,ordered,s0,s1,s2,s3,lastAll,all' if os.getenv('MOTIF_STRICT') else '')+',total',flush=True)
for phase,name in [('spec26','spec26_prefix.csv'),('spec26_phase2','spec26_phase2.csv')]:
 for r in csv.DictReader((root/'inputs'/name).open()):
    src=root/'scratch/traces'/phase/r['path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==r['sha256']
    if sys.argv[1:] and not r['name'][:3] in sys.argv[1:]:continue
    subprocess.run([here/'.build/motifs',src,r['name']],env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2'),check=True)
