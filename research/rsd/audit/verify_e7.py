"""Match E7 archived events to the E1 baseline and classify 64-slot active-list flushes."""
from pathlib import Path
import sys

EX = Path(__file__).resolve().parent.parent / 'experiments'


def check(ok, cause):
    if not ok:
        raise ValueError(cause)


def flushed(recovery, op):
    _, _, _, _, head, tail, all_slots = recovery
    return bool(int(all_slots)) or (int(op[5])-int(head)) % 64 < (int(tail)-int(head)) % 64


def audit(h, source):
    lines = (EX/'E7'/f'events{h}.txt').read_text().splitlines()
    native = (EX/'E1'/f'sort_{h}_native.txt').read_text().splitlines()
    keys = ('MARKER ', 'APPLIED ', 'REQUEST ', 'Elapsed cycles:', 'Simulation result:', 'Num of ')
    check([l for l in lines if l.startswith(keys)] == [l for l in native if l.startswith(keys)], h)
    if source:
        original = (source/str(h)/'sim.log').read_text().splitlines()
        check(lines == [l for l in original if l.startswith(keys + ('EV ',))], h)
    events = [l.split() for l in lines if l.startswith('EV ')]
    violations = [x for x in events if x[2] == 'S' and x[7] == '1']
    applied = [x.split() for x in lines if x.startswith('APPLIED ')]
    check(len(violations) == len(applied) == 3, (h, 'missing events'))
    for st, write in zip(violations, applied):
        t = int(st[1])
        ix = int(write[3])
        check(int(write[1]) == t+1 and write[4] == '0' and st[9] == '0', st)
        ld, = [x for x in events if x[2] == 'L' and int(x[1]) == t]
        check(ld[3] == st[8] and ld[6] == st[6] and ld[8] == '1', (ld, st))
        check((int(ld[3], 16) >> 2) % 1024 == ix, ld)
        br, = [x for x in events if x[2] == 'B' and int(x[1]) == t]
        # Limit joins to nearby edges. An SID may wrap elsewhere in the same call.
        nearby = [x for x in events if t < int(x[1]) <= t+32]
        redirect = [x for x in nearby if x[2] == 'R' and int(x[1]) == t+1]
        memory = [x for x in nearby if x[2:4] == ['R', 'REFETCH_TYPE_STORE_NEXT_PC']
                  and (int(st[5])+1) % 64 == int(x[4])]
        def commits(op):
            return [x[1] for x in nearby if x[2] == 'C' and x[3:5] == op[3:5]]
        check(not commits(ld), ld)
        drop = False
        details = []
        if redirect:
            rec, = redirect
            check(br[8] == '1' and rec[3] == 'REFETCH_TYPE_BRANCH_TARGET' and
                  (int(br[5])+1) % 64 == int(rec[4]) and flushed(rec, ld), (br, rec))
            drop = flushed(rec, st)
            details.append(f'branch [{rec[4]},{rec[5]}) at {rec[1]}')
        else:
            check(br[8] == '0', br)
        if drop:
            check(commits(br) and not commits(st) and not memory, (br, st))
        else:
            rec, = memory
            check(commits(st) and not flushed(rec, st), (st, rec))
            details.append(f'store recovery [{rec[4]},{rec[5]}) at {rec[1]}')
        def token(op):
            return f'{op[2]}{int(op[3],16):x}#{op[4]}/{op[5]}'
        print(f'h{h} index {ix} at {t}: {token(br)} {br[6]}->{br[7]} {token(st)} {token(ld)} '
              f'addr {st[6]}, {", ".join(details)}, store commit {",".join(commits(st)) or "none"}, '
              f'gate1={int(drop)} gate2={int(bool(redirect))}')


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('Usage: python3 -B verify_e7.py [RAW_E7_DIRECTORY]')
    for h in (6, 10):
        audit(h, Path(sys.argv[1]) if len(sys.argv) == 2 else None)
