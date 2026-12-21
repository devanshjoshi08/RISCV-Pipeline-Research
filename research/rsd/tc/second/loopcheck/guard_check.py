"""Check the archived guard evidence or regenerate it from the pristine SoomRV sources."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from guard_test import HERE, check_guard

def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--soom',type=Path,help='Replay with Verilator from a pristine SoomRV tree')
    args = ap.parse_args()
    check_guard()
    pins = {
        'guard.cpp':'90eb788aa3314b4649e586dad4333bc574f7394c102ecf11774d5547a09a21c4',
        'guard_probe.sv.in':'452894050b1eeba0b0c8e96f4e633ed235ecd296b3047df0cc0e7d6047dd16e2',
        'guard_test.py':'5aa534ff1a923e8f5f7fcf103ce6185c91bee5942ca6b8a63858b0ca0b28c7c7',
        'guard_expected.txt':'4dbecdbac9cb27058a8a2828f098e75d7cbd5476ced472884f8ab3e0a86405c1',
    }
    for name,digest in pins.items():
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    expected = (HERE/'guard_expected.txt').read_bytes()
    assert expected.count(b'AUDIT FIFO\n')==3
    if args.soom:
        observed=subprocess.check_output([sys.executable,'-B',HERE/'guard_test.py',args.soom.resolve()])
        assert observed==expected,observed
    print('Replayed' if args.soom else 'Archived',expected.decode().strip())

if __name__=='__main__':
    main()
