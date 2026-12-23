"""Focused Berti shift checks and replay on copies of unchanged source."""
import os,subprocess,sys,importlib.util,difflib,argparse
from pathlib import Path
V=Path(__file__).resolve().parent
root=V.parent
W=root/'scratch/valid'
def load_champ():
    p=root/'correction/build.py'
    spec=importlib.util.spec_from_file_location('copy_champ',p)
    z=importlib.util.module_from_spec(spec);spec.loader.exec_module(z);return z
champ=load_champ()
d,od,sha=champ.d,champ.od,champ.sha
cxx=os.getenv('CXX','c++');pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
cfg=champ.names[1]
berti=d/'prefetcher/berti/berti.cc'
def compile_one(mode):
    W.mkdir(exist_ok=True,parents=True)
    s=base=berti.read_text()
    if mode in ['keep','bound','checked']:
        for idx,num in [('i',3),('j',1)]:
            needle='if ((((uint64_t)1 << '+idx+') & u_vector)'
            assert s.count(needle)==num
            if mode=='keep':
                target='if ((((uint64_t)1 << (static_cast<unsigned>('+idx+') & 63u)) & u_vector)'
            else:
                target='if (static_cast<uint64_t>('+idx+') < L1D_PAGE_BLOCKS && (((uint64_t)1 << '+idx+') & u_vector)'
            s=s.replace(needle,target)
    if mode in ['keep','bound']:
        patch=V/(mode+'.diff')
        diff=''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),'dpc4/berti.cc',mode+'/berti.cc'))
        if patch.exists():assert patch.read_text()==diff
        else:patch.write_text(diff)
    wd=W/mode;wd.mkdir(exist_ok=True)
    src=wd/'berti.cc';src.write_text(s)
    flags=['-fsanitize=shift']if mode in ('stock_diag','checked')else []
    opts=['-O3','-std=c++17','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-Iprefetcher/berti','-DCHAMPSIM_MODULE']
    subprocess.run([cxx,*opts,*flags,'-c',src,'-o',wd/'berti.o'],cwd=d,check=True)
    return flags
def link(mode,lane,flags=None):
    wd=W/mode
    if flags is None:flags=['-fsanitize=shift']if mode in ('stock_diag','checked')else []
    objs=sorted(od.glob('*.cc.o'));assert len(objs)==39
    def subst(name,here):
        assert here.exists(),here
        objs[objs.index(od/(name+'.cc.o'))]=here
    subst('prefetcher_berti_berti',wd/'berti.o')
    extra=[]
    if lane=='guard':
        subst('src_ooo_cpu',champ.work/'guard/ooo_cpu.o')
    else:
        subst('src_generated_environment',champ.work/'monitor/generated_environment.o')
        if lane in ['warm','frozen']:
            subst('src_ooo_cpu',root/'scratch'/lane/'cpu.o')
        elif lane.startswith('timed'):
            subst('src_ooo_cpu',root/'scratch/timed/cpu.o')
            extra.append(root/'scratch/timed'/lane[5:]/'bridge.o')
        elif lane=='monitor':subst('src_ooo_cpu',champ.work/'monitor/ooo_cpu.o')
        elif lane=='ip':subst('src_ooo_cpu',champ.work/'ip/cpu.o')
        else:raise ValueError(lane)
    exe=wd/lane
    subprocess.run([cxx,*flags,*objs,*extra,od/(cfg+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=d,check=True)
    print(mode,lane,sha(exe),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--mode',nargs='+',default=['stock_diag','checked','keep','bound'])
    p.add_argument('--lane',nargs='+',default=['warm'])
    args=p.parse_args()
    for mode in args.mode:
        fl=compile_one(mode)
        for lane in args.lane:link(mode,lane,fl)
