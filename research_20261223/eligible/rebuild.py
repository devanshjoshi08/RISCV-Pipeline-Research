"""Test the patched source and linked executables without altering archived objects."""
import sys,shutil
import link
p=link.W/'verifyrebuild'
p.mkdir(exist_ok=True)
for name in ('ref.h','cpu.o'):shutil.copy2(link.W/name,p/name)
old=link.W;link.W=p;sys.argv.append('short');link.bridge()
for name in ['model.o']+['short-'+k for k in link.champ.names]:
    h=link.champ.sha(p/name)
    print(name,h,'same',link.champ.sha(old/name)==h)
    assert link.champ.sha(old/name)==h
