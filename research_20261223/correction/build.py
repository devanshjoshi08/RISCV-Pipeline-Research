"""Build the official single-core full-bandwidth DPC4 pair in scratch."""
import re,hashlib,os,subprocess,sys,tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=root/'scratch/champ';d=work/'dpc4';od=work/'build'
rev='6513c5c45212ca677a9f046a51f278a70b0360f0'
names=['1C.fullBW.nopref','1C.fullBW.baseline']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dependency(path,url,key):
    p=work/path
    if not p.exists():
        p.parent.mkdir(exist_ok=True,parents=True)
        subprocess.run(['curl','--retry','3','-fsSL',url,'-o',p],check=True)
    if sha(p)!=key:raise RuntimeError(p)
    return p
def fetch():
    work.mkdir(exist_ok=True,parents=True)
    if not d.exists():
        subprocess.run(['git','clone','--quiet','--no-checkout','https://github.com/CMU-SAFARI/ChampSim.git',d],check=True)
        subprocess.run(['git','checkout','--detach',rev],cwd=d,check=True)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=d,text=True).strip()==rev
    cli=dependency('cli.tar.gz','https://codeload.github.com/CLIUtils/CLI11/tar.gz/refs/tags/v2.5.0','17e02b4cddc2fa348e5dbdbb582c59a3486fa2b2433e70a0c3bacb871334fd55')
    if not (work/'CLI11-2.5.0/include/CLI/CLI.hpp').exists():
        with tarfile.open(cli)as t:t.extractall(work,filter='data')
    dependency('nlohmann/json.hpp','https://raw.githubusercontent.com/nlohmann/json/v3.12.0/single_include/nlohmann/json.hpp','aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63')
def build():
    fetch()
    subprocess.run([sys.executable,'-B','config.sh','--join','chain','--no-compile-all-modules',*[f'dpc4/{p}.json'for p in names]],cwd=d,check=True)
    config=(d/'_configuration.mk').read_text()
    ids={n:tag for tag,n in re.findall(r'# Build ID: (\w+)\n# Executable: ./bin/([^\n]+)',config)}
    assert sorted(ids)==sorted(names)
    modules=['btb/basic_btb','branch/perceptron','prefetcher/berti','prefetcher/no','prefetcher/pythia','replacement/drrip','replacement/lru']
    # Both selected builds lack legacy modules. These are the two empty
    # include-guard artifacts produced by Makefile lines 175-206.
    assert not any((d/m/'__legacy__').exists() for m in modules)
    for filename,macro in [('module_decl.inc','CHAMPSIM_LEGACY_MODULE_DECL'),('legacy_bridge.h','CHAMPSIM_LEGACY_BRIDGE')]:
        (d/'.csconfig'/filename).write_text(f'#ifndef {macro}\n#define {macro}\n#endif\n')
    paths=[str(p.relative_to(d))for s in ['src',*modules]for p in sorted((d/s).rglob('*.cc'))if p.name!='main.cc']
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++');od.mkdir(exist_ok=True)
    opts=['-std=c++17','-O3','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include']
    tasks={p:(p,([]if p.startswith('src/')else['-DCHAMPSIM_MODULE']))for p in paths}
    for name,tag in ids.items():tasks[name]=('src/main.cc',['-DCHAMPSIM_BUILD=0x'+tag])
    def compile_one(k):
        p,special=tasks[k];out=od/(k.replace('/','_')+'.o');log=out.with_suffix('.log')
        command=[cxx,*opts,*special,'-c',p,'-o',out]
        if '--incremental'in sys.argv and out.exists()and (d/p).stat().st_mtime_ns<out.stat().st_mtime_ns:return k,out
        with log.open('w')as f:
            f.write(' '.join(map(str,command))+'\n');f.flush()
            code=subprocess.run(command,cwd=d,stdout=f,stderr=f).returncode
        print(k,code,flush=True)
        return k,out if not code else None
    with ThreadPoolExecutor(int(os.getenv('JOBS',3)))as pool:objects=dict(pool.map(compile_one,tasks))
    failed=[p for p,o in objects.items()if o is None]
    if failed:raise RuntimeError(failed)
    for name in names:
        subprocess.run([cxx,*[objects[k]for k in paths],objects[name],'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',od/name],cwd=d,check=True)
        print(name,sha(od/name))
if __name__=='__main__':build()
