"""Check the archived unit results and optionally replay the nominal lookup map."""
import argparse
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from extract import HERE,check,cone
sys.path.insert(0,str(HERE.parents[2]/'synthesis'))
from run import DIGEST

def read(log):
    match=re.search(r'ABC: WireLoad = "none".*Gates =\s*(\d+).*Delay =\s*([.\d]+) ps',log)
    area=re.search(r"Chip area for module .*Lookup.*?:\s*([.\d]+)",log)
    path=re.search(r'ABC: Start-point = \S+ \(([^)]+)\).*?End-point = \S+ \(([^)]+)\)',log)
    assert match and area and path
    assert re.search(r'of which used for sequential elements:\s*0\.0+ ',log)
    assert 'Found and reported 0 problems.' in log
    return match[1],area[1],match[2],path[1],path[2]

def remap(lib):
    assert sha256(lib.read_bytes()).hexdigest()==DIGEST
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        shutil.copyfile(lib,d/'cells.lib')
        shutil.copyfile(HERE/'map.ys',d/'map.ys')
        (d/'Lookup.sv').write_text(cone())
        (d/'constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')
        out=subprocess.check_output([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s','map.ys'],
                                    text=True,cwd=d)
        result=read(out)
        cells=json.loads((d/'mapped.json').read_text())['modules']['Lookup']['cells']
        assert len(cells)==int(result[0])
        return result

def main():
    if not __debug__: raise RuntimeError('Run with assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--map',type=Path,help='Path to pinned Nangate45 typical liberty file')
    ap.add_argument('--simulate',action='store_true',help='Recompile and rerun Verilator')
    args=ap.parse_args()
    check()
    assert sha256(cone().encode()).hexdigest()=='f7e0a6e9896c1e53960dceef714ee4c234e035010c74be29880afbf15f14be3e'
    archived=gzip.decompress((HERE/'map.log.gz').read_bytes())
    assert sha256(archived).hexdigest()=='e568137f93648b3b77d75b895680c7de8a20579317cb9d85c00637e1be601ac1'
    score=read(archived.decode())
    if args.map: assert remap(args.map.resolve())==score
    print('Lookup gates, area (um^2), delay (ps), start, end',*score,flush=True)
    expected=(HERE/'expected.txt').read_bytes()
    assert sha256(expected).hexdigest()=='9de31f8fb76c02ae6d57009d7dc530b367806a82c79d93a6a9272a2c07c249c0'
    if args.simulate: assert subprocess.check_output(['bash',str(HERE/'run.sh')])==expected
    print('Replayed' if args.simulate else 'Archived',expected.decode().strip())

if __name__=='__main__': main()
