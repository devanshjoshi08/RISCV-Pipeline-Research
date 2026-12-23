"""Reconstruct local CBP source variants using pinned upstream commit and PIP archive.
No prior build products are reused. Fresh output is created beside this script.
"""
from pathlib import Path
import argparse,sys,tarfile,subprocess,hashlib,shutil,tempfile
HERE=Path(__file__).resolve().parent
PIN='607496629452740887dc1b90a46834cc90dda1e0'
PIP_HASH='7d59ed358f489bb13700ff972d09680680506d801599dfb4767479cf3ece3236'
def digest(root):
    m=hashlib.sha256()
    for p in sorted(root.rglob('*')):
        if p.is_file() and (p.suffix in {'.cc','.h','.hpp','.cpp','.c'} or p.name in {'Makefile','LICENCE'}):
            m.update(p.relative_to(root).as_posix().encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
    return m.hexdigest()
def create(repo,pip,out):
    out.mkdir()
    src=out/'large';src.mkdir()
    with subprocess.Popen(['git','-C',repo,'archive',PIN],stdout=subprocess.PIPE) as proc:
        subprocess.run(['tar','xf','-'],stdin=proc.stdout,cwd=src,check=True)
        if proc.wait():raise RuntimeError('archive failed')
    subprocess.run(['git','apply','--whitespace=nowarn',HERE/'cbp_baseline.diff'],cwd=src,check=True)
    f='cond_branch_predictor_interface.cc'
    raw=(src/f).read_text()
    if raw.count('"cbp2016_tage_sc_l.h"')!=1:raise ValueError(f)
    (src/f).write_text(raw.replace('"cbp2016_tage_sc_l.h"','"cbp2016_tage_sc_l_192kb.h"'))
    if pip is not None:
        if hashlib.sha256(pip.read_bytes()).hexdigest()!=PIP_HASH:raise ValueError('unexpected archive hash')
        dest=out/'pip';shutil.copytree(src,dest)
        with tempfile.TemporaryDirectory(dir=out) as t:
            with tarfile.open(pip) as archive:archive.extractall(t,filter='data')
            unpack=Path(t)/'cbp2025-pip'
            shutil.copytree(unpack/'idioms',dest/'idioms')
            for x in [f,'cbp2016_tage_sc_l.h','my_cond_branch_predictor.h','LICENCE']:
                shutil.copyfile(unpack/x,dest/x)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo',type=Path)
    p.add_argument('--pip',type=Path,help="Cambridge data repository cbp2025-pip.tar.xz")
    p.add_argument('--dest',type=Path,default=HERE/'cbp_sources')
    p.add_argument('--reference',type=Path)
    a=p.parse_args()
    create(a.repo.resolve(),a.pip,a.dest)
    for folder in sorted(a.dest.iterdir()):
        d=digest(folder);print(folder.name,d)
        if a.reference and digest(a.reference/folder.name)!=d:raise ValueError((folder,'source difference'))
if __name__=='__main__':main()
