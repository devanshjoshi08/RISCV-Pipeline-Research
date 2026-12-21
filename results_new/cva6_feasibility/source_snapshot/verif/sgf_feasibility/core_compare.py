#!/usr/bin/env python3
"""Compare architectural (RVFI) results, preserving exact retire rows."""
import argparse, re, sys
from pathlib import Path

ROW = re.compile(r'^RVFI test=(\S+) order=(\d+) pc=([0-9a-f]+) insn=([0-9a-f]+) rd=(\d+) wdata=([0-9a-f]+) trap=(\d+)$')
SIG = re.compile(r'^SIGNATURE test=(\S+) (?:value=([0-9a-f]+)|trap pc=([0-9a-f]+))')
def parse(path):
    rows, sig = [], None
    for line in Path(path).read_text(errors='replace').splitlines():
        m = ROW.match(line)
        if m: rows.append(m.groups()[1:])
        m = SIG.match(line)
        if m: sig = m.groups()
    if not rows or not sig: raise SystemExit(f'{path}: missing RVFI retire rows or signature')
    return rows, sig
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('baseline'); ap.add_argument('candidate'); ns=ap.parse_args()
    b, bs = parse(ns.baseline); c, cs = parse(ns.candidate)
    if b != c or bs != cs:
        print('ARCHITECTURAL MISMATCH'); print('baseline signature:', bs); print('candidate signature:', cs)
        for n, pair in enumerate(zip(b,c)):
            if pair[0] != pair[1]: print('first differing retired row', n, pair); break
        sys.exit(1)
    print(f'ARCHITECTURAL MATCH rows={len(b)} signature={bs}')
if __name__ == '__main__': main()
