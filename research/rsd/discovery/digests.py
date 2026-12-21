"""Maintainer tool. Hash tracked files after staging changes at release time, excluding the older digest list's entries."""
import subprocess,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=root)
prior={s.split('  ',1)[1] for s in (root/'SHA256SUMS').read_text().splitlines()}
dest='discovery/SHA256SUMS'
records=[]
for file in git('ls-files','-z','--','.').decode().split('\0'):
    if not file or file==dest or file in prior:continue
    data=(root/file).read_bytes()
    records.append(hashlib.sha256(data).hexdigest()+'  '+file+'\n')
if git('diff','--name-only','--','.',':!discovery/SHA256SUMS'):
    raise SystemExit('Stage intended changes before creating digests')
(root/dest).write_text(''.join(records))
print(len(records),'additional tracked records')
