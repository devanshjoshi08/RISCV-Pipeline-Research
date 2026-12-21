"""Map the pinned one-port-per-direction backup file. Run from fresh scratch."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess as sp
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
PINS = {
    'RegFileRTL.sv':'8a1ad96ccd006dd4f735f3f6f01432227a3b3e211a12a8de2d9b78453e21ae1b',
    'BranchPredictor.sv':'9780695ab6ba3b67570b490f7843f69e8425cb5b6064479de4b11bfb8713659a',
    'Config.sv':'1bcafabb5508fcf1600c00611a700ef294ce85f721c1914fae0d76f26fb80e7b',
    'Include.sv':'521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6'
}
FILES = [7,64,71,80,87]
LIVE = [7,64,71]
JOBS = [('RegFile',n,'file'+str(n)) for n in FILES]+[('Live',n,'live'+str(n)) for n in LIVE]


def yosys(script,log):
    with Path(log).open('w') as f:
        sp.run([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s',script],
               check=True,stdout=f,stderr=sp.STDOUT)


def generate(root):
    for name,h in PINS.items():
        assert hashlib.sha256((root/'src'/name).read_bytes()).hexdigest()==h,name
    shutil.copyfile(root/'src/RegFileRTL.sv','RegFileRTL.sv')
    shutil.copyfile(HERE/'live.sv','live.sv')
    sys.path.insert(0,str(HERE.parents[2]/'synthesis'))
    from run import DIGEST,LIBRARY,digest
    from audit import SOURCE,EXPECTED
    for file,url,h in [('cells.lib',LIBRARY,DIGEST),('cells.lef',SOURCE,EXPECTED)]:
        if not Path(file).is_file():
            sp.run(['curl','-fsSL','--retry','3',url,'-o',file],check=True)
        assert digest(file)==h
    Path('constraints').write_text('set_driving_cell BUF_X1\nset_load 4.0\n')
    commands=['read_liberty -ignore_miss_func -ignore_miss_dir cells.lib',
              'write_verilog -noattr cells.v','design -reset']
    for module,width,name in JOBS:
        rf = module=='RegFile'
        rtl = 'RegFileRTL.sv' if rf else 'live.sv'
        extra = '-set SIZE 32 -set NUM_READ 1 -set NUM_WRITE 1' if rf else ''
        commands.append(f'''log ==== {name} ====
read_verilog -sv {rtl}
chparam -set WIDTH {width} {extra} {module}
synth -top {module} -noabc
dfflibmap -liberty cells.lib
abc -liberty cells.lib -constr constraints
clean
read_liberty -lib -ignore_miss_func -ignore_miss_dir cells.lib
check -assert
stat -liberty cells.lib
rename {module} mapped_{name}
write_json {name}.json
write_verilog -noattr {name}.v
design -reset''')
    Path('map.ys').write_text('\n'.join(commands)+'\n')
    yosys('map.ys','map.log')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('checkout',type=Path)
    generate(p.parse_args().checkout.resolve())
