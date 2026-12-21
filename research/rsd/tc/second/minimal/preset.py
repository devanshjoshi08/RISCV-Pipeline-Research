"""Check proof cases and archived RTL evidence. Use --run for a fresh Verilator replay."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
RTL = HERE.parent / 'encoding' / 'append.svh'
PINS = {
    RTL: '0a7ebf90f7d6b107030c837b4f9d2cd3bfb7dde727325b9d30c57d07d1776627',
    HERE / 'preset.cpp': 'cb7c977402c50f6dc01016097efbbbf8216231b0a41ca75e1503e2fc48f41dd3',
    HERE / 'preset.sv': '8be2844ffffc6ac6881a19f580ad4914cd3092577b4fa8ba4fd01c16c5ee09b3',
    HERE / 'preset.txt': '1fd1265b534f569b3bad5eb4c16552ab252fbbd74072b90d0a046f60ddd76daf',
}

def check_words():
    # Each 12-bit word serves as an initial backward phase and determines
    # a distinct forward stream. Chronological order is most recent past's
    # reverse. Each forward stream starts with a unique 12-bit block.
    phases = range(4096)
    inputs = [tuple((p >> (11-j)) & 1 for j in range(12)) for p in phases]
    assert len(set(inputs)) == 4096
    for i in range(63):
        t = 63-i
        if i < 8:
            # A phase may be chosen for every assignment of i younger bits.
            assert {tuple(reversed(x))[:i] for x in inputs} == {
                tuple((p >> j) & 1 for j in range(i)) for p in range(1 << i)}
            assert t+i == 63 and t >= 56
        else:
            j = max(t,12)
            assert 12 <= j < 56 and j >= t > j-12 >= 0
            assert 0 <= j-t < i and j-t < 56
            # New position j-12 can oppose either possible shared old bit.
            assert {x[(t-1-(j-12)) % 12] for x in inputs} == {0,1}
    # Additional one-bit observation F in review.md. At a fixed phase,
    # the high-byte contribution to F is marker XOR countdown parity.
    # Compare the short marker at length 63 with each full state.
    for a in range(128):
        marker = (1, 127 & 1)
        full = (a & 1, max(a-1,0) & 1)
        assert marker != full
    for m in range(1,7):
        d = 1 << m
        n = 128-d
        # Phase contributions are identical for any pair at a fixed phase.
        sig = [tuple(max(a-t,0) % d for t in range(n+1)) for a in range(128)]
        assert len(set(sig)) == 128
        assert sig[127-d][:-1] == sig[127][:-1]
        assert sig[127-d][-1] != sig[127][-1] and n >= 63

def run():
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        for source in (RTL,HERE/'preset.cpp',HERE/'preset.sv'):
            shutil.copyfile(source,work/source.name)
        cmd = ['verilator','--cc','--exe','--build','--assert','-j','1',
               '--top-module','Preset','preset.sv','preset.cpp','-CFLAGS','-std=c++17']
        result = subprocess.run(cmd,cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(result.stdout.decode(errors='replace')[-3000:])
        return subprocess.check_output([work/'obj_dir'/'VPreset'],cwd=work)

def main():
    if not __debug__:
        raise RuntimeError('Python assertions are required')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',action='store_true',help='Rebuild and run the RTL experiment')
    args = ap.parse_args()
    for src,digest in PINS.items():
        assert sha256(src.read_bytes()).hexdigest() == digest, src
    check_words()
    expected = (HERE/'preset.txt').read_bytes()
    if args.run:
        assert run() == expected
    print('PASS 4096 words, 63 position cases, 6 low-bit masks')
    print('Replayed' if args.run else 'Archived',expected.decode().strip())

if __name__ == '__main__':
    main()
