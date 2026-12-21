"""Freeze or verify tracked files inside this investigation only."""
from pathlib import Path
import hashlib,sys,subprocess
root=Path(__file__).resolve().parent
target=root/'SHA256SUMS'
def digest(f):return hashlib.sha256((root/f).read_bytes()).hexdigest()
if sys.argv[1:]==['--write']:
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=root)
    if git('diff','--name-only','--','.',':!SHA256SUMS'):
        raise RuntimeError('Stage intended chain study changes before creating the list')
    files=git('ls-files','-z','--','.').decode().split('\0')
    target.write_text(''.join(digest(p)+'  '+p+'\n' for p in files if p and p!='SHA256SUMS'))
elif sys.argv[1:]:raise ValueError('Pass --write or no argument')
entries=target.read_text().splitlines()
for row in entries:
    h,p=row.split('  ',1)
    if h!=digest(p):raise RuntimeError(p)
print(len(entries),'Chain study source and evidence files match')
