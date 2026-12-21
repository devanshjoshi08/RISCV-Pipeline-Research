#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
art=$(cd "$here/../../../run" && pwd)
target=$1
test ! -e "$target"
export JOBS=2
python3 -B - "$art" "$here" "$target" <<'PY'
from pathlib import Path
import shlex,subprocess,sys
art,here,target=map(Path,sys.argv[1:])
s=(art/'build.sh').read_text()
start='art=$(cd "$(dirname "$0")" && pwd)'
needle='mkdir -p ../Project/Verilator/obj_dir'
assert s.count(start)==s.count(needle)==1
s=s.replace(start,'art='+shlex.quote(str(art))).replace(needle,
    'python3 -B '+shlex.quote(str(here/'patch.py'))+'\n'+needle)
subprocess.run(['bash','-c',s,'build.sh',target],check=True)
PY
