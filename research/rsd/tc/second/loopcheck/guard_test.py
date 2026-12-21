"""Build an isolated V8-guard test from the exact update FIFO and patched RTL."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import sys
from extract import HERE,LOOP,check
GUARD='1513e51b30ccefa875883408b84a9b632b7f4be58899ef74e7935a0aedcc5ece'
PIN={
    'BranchPredictor.sv':'9780695ab6ba3b67570b490f7843f69e8425cb5b6064479de4b11bfb8713659a',
    'Include.sv':'521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6',
    'Config.sv':'1bcafabb5508fcf1600c00611a700ef294ce85f721c1914fae0d76f26fb80e7b',
    'lib/FIFO.sv':'75537df06440ea985a7a9da6d7ef94e9bc090b63146a85cecdf2f9997f8d8f52',
}
def prepare(soom,work):
    src=work/'src'
    src.mkdir()
    for name,digest in PIN.items():
        data=(soom/'src'/name).read_bytes()
        assert sha256(data).hexdigest()==digest,name
        (src/Path(name).name).write_bytes(data)
    subprocess.run([sys.executable,'-B',str(LOOP/'guard.py'),str(work)],check=True)
    s=(src/'BranchPredictor.sv').read_text()
    inc=(src/'Include.sv').read_text()
    end=inc.index('} BPUpdate;')+len('} BPUpdate;')
    typ=inc[inc.rindex('typedef struct packed',0,end):end]
    initial=s[:s.index('endmodule')+len('endmodule')]
    fifo=s[s.index('logic updFIFO_deq;'):s.index('always_comb begin\n    OUT_fetchLimit')]
    arb=s[s.index('always_comb begin\n    OUT_pcFileRead.addr'):s.index('typedef struct packed\n{\n    BranchTargetSpec tgtSpec;')]
    gates=s[s.index('wire tc_raw;'):s.index('`ifdef VERILATOR\nalways @(posedge clk) begin\n    if (!rst && tc_train')]
    probe=(HERE/'guard_probe.sv.in').read_text()
    for name,value in [('Trip',initial),('BPUpdate',typ),('FIFO and arbitration',fifo+arb),
                       ('Gate logic',gates.replace('wire tc_raw;', "wire tc_raw=1'b1;"))]:
        assert value and probe.count('/* '+name+' */')==1
        probe=probe.replace('/* '+name+' */',value)
    (work/'GuardProbe.sv').write_text(probe)
def check_guard():
    check()
    assert sha256((LOOP/'guard.py').read_bytes()).hexdigest()==GUARD

def main():
    if not __debug__: raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('soom',type=Path)
    a=ap.parse_args()
    check_guard()
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        prepare(a.soom.resolve(),work)
        with (work/'build.log').open('w') as log:
            rc=subprocess.run(['verilator','--cc','--exe','--build','-j','1','--assert',
                '-Wno-fatal','--top-module','GuardProbe','src/FIFO.sv','GuardProbe.sv',
                str(HERE/'guard.cpp'),'-CFLAGS','-std=c++17'],
                cwd=work,stdout=log,stderr=subprocess.STDOUT)
        if rc.returncode:
            print((work/'build.log').read_text()[-2800:],file=sys.stderr)
            rc.check_returncode()
        result=subprocess.check_output([str(work/'obj_dir/VGuardProbe'),'+loop_rule=2'],cwd=work)
        sys.stdout.buffer.write(result)
if __name__=='__main__': main()
