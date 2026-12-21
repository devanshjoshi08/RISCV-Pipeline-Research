#!/usr/bin/env python3
"""Capture isolated feasibility source changes and small logs, never build binaries."""
import hashlib, json, shutil, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = Path('/Users/satya_anandh/Developer/cva6-sgf-feasibility')
def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args])
tracked = git('diff', '--name-only').decode().splitlines()
new = git('ls-files', '--others', '--exclude-standard').decode().splitlines()
files = sorted(set(tracked + [p for p in new if '/build/' not in p and '/.build/' not in p]))
manifest = {'base_commit': git('rev-parse', 'HEAD').decode().strip(),
            'branch': git('branch', '--show-current').decode().strip(),
            'checkout': str(REPO), 'files': {}}
(HERE/'tracked_changes.patch').write_bytes(git('diff', '--binary'))
for rel in files:
    src = REPO/rel
    if not src.is_file():
        continue
    dst = HERE/'source_snapshot'/rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    manifest['files'][rel] = hashlib.sha256(src.read_bytes()).hexdigest()
for src in (REPO/'verif/sgf_feasibility/build').rglob('*.log'):
    if src.parent.name not in {'baseline', 'candidate'}:
        continue
    dst = HERE/'logs'/src.relative_to(REPO/'verif/sgf_feasibility/build')
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
(HERE/'source_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print(f"Captured {len(manifest['files'])} source files")
