"""Independent checker for native little-endian timing.bin and the three event tables.

No frontier or leverage code is imported. Requires Python 3.9+, stdlib only.
Usage: python3 -B audit.py WINDOW_DIR TEACHER_LABELS_BIN
"""
import csv
import hashlib
import json
import lzma
import mmap
import struct
import sys
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

assert __debug__, "This checker requires assertions"
root = Path(__file__).resolve().parents[2]
w, labels = map(Path, sys.argv[1:])
group, category = w.name.split('_')
truth = next(row for row in csv.DictReader((root/'horizon/teacher/inputs.csv').open())
             if row['window'] == group and row['category'] == category)
teacher = labels.read_bytes()
assert hashlib.sha256(teacher).hexdigest() == truth['sha256']
answers = struct.iter_unpack('<6Q', teacher)
stock = json.loads(lzma.decompress((root/'tc/cbp/logs.json.xz').read_bytes()))[w.name+'_-1']
assert stock.encode() == (w/'sim.log').read_bytes()
epochs = [list(map(int, (r[0], r[1], r[2], r[4], r[5], r[10])))
          for r in map(str.split, stock.split('PER EPOCH MEASUREMENTS')[-1].splitlines())
          if r and r[0].isdecimal()]
assert len(epochs) == 7
fp = (w/'timing.bin').open('rb')
packed = mmap.mmap(fp.fileno(), 0, access=mmap.ACCESS_READ)
rec = struct.Struct('<Q8BQQIIIIQ')
print(w.name, 'stock and teacher SHA pass')
for name in ['timing.bin', 'events', 'loads', 'path', 'sim.log']:
    data = packed if name == 'timing.bin' else (w/name).read_bytes()
    print(name, hashlib.sha256(data).hexdigest())

# Internally 1..N are dynamic pieces. Source 0 means no observed producing piece.
N = len(packed)//rec.size
F, R, I, X, P, Q, T = [array('I', [0])*(N+1) for _ in range(7)]
K, missing, scalar, flags_by_issue = [bytearray(N+1) for _ in range(4)]
past_reads, past_writes = defaultdict(list), defaultdict(list)
tables = {name: iter(csv.reader((w/name).open())) for name in ['events', 'path', 'loads']}
stats = Counter()
totals = [0]*16


def check(table, row):
    ref = list(map(int, next(tables[table])))
    assert row == ref, (table, row, ref)
    stats[table+'_rows'] += 1


def row(p):
    return rec.unpack_from(packed, rec.size*(p-1))


def parents(n):
    return P[n], Q[n], T[n]


def last(n):
    return max(parents(n), key=lambda p: (X[p], p))


def bounded(n, by):
    todo, ops, reads = list(reversed(parents(n))), set(), set()
    unsupported = False
    while todo:
        j = todo.pop()
        if X[j] <= by or j in ops:
            continue
        if K[j] == 0:
            ops.add(j)
            if len(ops) == 5:
                ops.remove(j)
                return 6 if missing[n] or any(missing[i] for i in ops) else 5, 5, ()
            todo.extend(reversed(parents(j)))
        elif K[j] == 1:
            reads.add(j)
        else:
            unsupported = True
    code = (6 if missing[n] or any(missing[i] for i in ops) else 4 if unsupported
            else min(len(reads)+1, 3) if reads else int(bool(ops)))
    return code, len(ops), sorted(reads)


def reuse(p, when, same_pc):
    if not scalar[p]:
        return 0
    if I[p]+1 > when:
        return 1
    r = row(p)
    key = (r[9], r[8])
    stores = [past_writes.get(b, ()) for b in range(r[9], r[9]+r[8])]
    cut = max((s[k-1] if (k := bisect_left(s, p)) else 0) for s in stores)
    reads = past_reads[key]
    found = False
    for idx in range(bisect_left(reads, p)-1, -1, -1):
        q = reads[idx]
        prior = row(q)
        if same_pc and r[0] != prior[0]:
            continue
        if q < cut:
            return 3
        found = True
        if X[q] <= when:
            return 4 + int(r[10] == prior[10])
    return 2 if found else 6


def cone(n, at, line):
    # Mark a node if a path from the branch to it crosses no intervening load.
    # Reverse dynamic order permits all parent marks to be OR'ed before use.
    nodes = {n}
    stack = [n]
    while stack:
        for j in parents(stack.pop()):
            if X[j] > at and j not in nodes:
                nodes.add(j)
                stack.append(j)
    order = sorted(nodes)
    stats["cone_lane_anomaly"] += any(flags_by_issue[j] for j in order)
    clear = {n}
    for j in reversed(order):
        if j in clear and K[j] != 1:
            clear.update(parents(j))
    loads = {j for j in order if K[j] == 1}
    front = loads & clear
    internal = loads - front

    # Use differences instead of replaying absolute times. Every predecessor
    # contributes unused slack plus its advance. The tightest one limits delta.
    def advance(selected=(), priority=False):
        delta = {}
        for j in order:
            gain = R[j] - F[j] - 10
            for p in parents(j):
                gain = min(gain, R[j] - X[p] + delta.get(p, 0))
            if j in selected:
                gain = max(gain, min(X[j]-at-4, gain+X[j]-I[j]-4))
            elif priority and K[j] in (0, 3):
                gain += min(I[j]-R[j], max(0, I[j]-at-gain))
            assert 0 <= gain <= X[j]-at
            delta[j] = gain
        return delta[n]

    assert advance() == 0
    candidates = {p for p in loads if X[p]-I[p] > 4 and X[p]-at > 4}
    by = {p for p in candidates if I[p] < at}
    single = {p: advance({p}) for p in loads}
    assert not any(single[p] for p in loads-candidates)
    winner = max(candidates, key=lambda p: (single[p],p), default=0)
    best = single.get(winner,0)
    greedy = max((advance({winner,p}) for p in candidates), default=0)
    # Exhaustive pairs bound the loss from greedy choice in this model.
    if len(candidates) <= 24:
        exact = max((advance({p,q}) for p in candidates for q in candidates if q < p), default=best)
        assert exact >= greedy
        if exact > greedy:
            stats['greedy_short_events'] += 1
            stats['greedy_short_ticks'] += exact-greedy
    else:
        stats['exhaustive_pair_skips'] += 1
    stats['all_load_nodes'] += len(loads)
    stats['candidate_nodes'] += len(candidates)
    stats['terminal_candidate_nodes'] += len(front & candidates)
    stats['single_tests'] += len(single)
    stats['greedy_extensions'] += len(candidates)
    stats['events_best_gt_address'] += best>max((single[p] for p in by),default=0)
    stats['single_positive_no_address'] += best > 0 and not by
    joint = advance(loads)
    stats['joint8_singlelt2'] += joint >= 8 and best < 2
    result = [n-1, X[n]-F[n], len(nodes), len(front), len(candidates), len(by),
              single[line[0]] if line else 0, single[line[-1]] if line else 0,
              advance(front), advance(internal), best,
              max((single[p] for p in internal), default=0),
              max((single[p] for p in by), default=0), greedy, joint, advance(priority=True)]
    check('path', result)
    for k, v in enumerate(result):
        totals[k] += v


def branch(n, arch, cost, regs):
    at = F[n]+4
    p = last(n)
    depth, chain = 0, []
    while X[p] > at:
        if K[p] == 1:
            chain.append(p)
        elif not chain:
            depth += 1
        p = last(p)
    m = chain[0] if chain else 0
    code, count, reads = bounded(n, at)
    single = reads[0] if code == 2 else 0
    slack = X[n]-X[single] if single else 0
    room = max(0, min(slack,X[n]-at-count)-2)
    parent_time = X[last(n)]
    check('events', [n-1, arch, F[n], X[n], cost, parent_time, I[n], R[n],
                     bounded(n,F[n])[0], code, count, int(bool(m)), depth, F[m], I[m], X[m],
                     n-single if single else 0, slack, room, *regs])
    stats['charge_minus_age'] += cost-(X[n]-F[n])
    if X[n]-F[n] < 32:
        return
    stats['expensive_charge_minus_age'] += cost-(X[n]-F[n])
    stats['expensive_room'] += room
    stats['expensive_one_load'] += bool(single)
    x,y = reads if code == 3 and len(reads)==2 else (0,0)
    slow = [j for j in chain if X[j]-I[j] >= 16]
    deadline = X[n]-8
    check('loads', [n-1, F[n], X[n], cost, int(bool(m)), F[m], I[m], X[m], scalar[m],
                    reuse(m,deadline,False), reuse(m,deadline,True), len(chain), len(slow),
                    sum(I[j] < at for j in chain), int(any(j != m for j in slow)),
                    int(bool(x)), int(bool(x) and row(x)[9]//64 == row(y)[9]//64),
                    int(bool(x) and X[x]==X[y]), X[x], X[y],
                    *[reuse(j,deadline,same) for same in (False,True) for j in (x,y)]])
    cone(n, at, chain)


def scan():
    clocks = sum(e[2] for e in epochs)
    last_fetch = row(N)[12]
    lane = [bytearray(clocks+1), bytearray(clocks+1)]
    waits = [0,0]
    names = ['alu','ldst']
    owner = [0]*256
    arch = prev = epoch = cond = wrong = charge = 0
    for n, r in enumerate(rec.iter_unpack(packed), 1):
        pc,a,b,c,d,k,piece,flags,size,addr,val,x,f,i,ready,cost = r
        assert F[n-1] <= f and x <= clocks and i < x
        assert (flags>>1 & 3) == (k if k in (1,2) else 0)
        assert bool(flags & 8) == bool(cost) and (k==3 or not cost)
        F[n], R[n], I[n], X[n], K[n] = f,ready,i,x,k
        P[n], Q[n], T[n] = owner[a], owner[b], owner[c]
        missing[n] = (a<65 and not owner[a]) or (b<65 and not owner[b]) or (c<65 and not owner[c])
        assert ready == max(f+10,X[owner[a]],X[owner[b]],X[owner[c]]), (n,r)
        if a==65 and (b<65 or c<65):
            stats['zeroA_other_source'] += 1
        if d < 65:
            owner[d] = n
        mem = int(k in (1,2))
        used = lane[mem]
        t = ready
        limit = 8 if mem else 16
        while used[t] >= limit:
            t += 1
        if t != i:
            stats[names[mem]+('_prior_capacity' if t<i else '_excess')] += 1
            stats[names[mem]+'_anomaly_measured'] += arch>=400000
            flags_by_issue[n] = 1
        used[i] += 1
        waits[mem] += t-ready

        end = flags & 1
        arch += end
        if k == 1:
            assert x-i >= 2
            stats['load_pieces'] += 1
            if end and not piece and d<32 and 0<size<=8:
                scalar[n] = 1
                past_reads[addr,size].append(n)
        else:
            assert x-i == (3 if k==6 else 4 if k==7 else 1), (n,r)
        if k == 2:
            for byte in range(addr, addr+size):
                past_writes[byte].append(n)
        if k == 3:
            assert end
            outcome = flags >> 4 & 1
            # Teacher writes EX on callback. Outstanding executions past
            # the final fetch have no callback after trace termination.
            if x > last_fetch:
                stats['teacher_unresolved'] += 1
                stats['teacher_unresolved_wrong'] += bool(cost)
            expected = (n-1,pc,f,x if x<=last_fetch else 0,outcome^bool(cost),outcome)
            observed = next(answers)
            assert observed == expected, (n, observed, expected)
            cond += 1
            if cost:
                assert cost >= x-f
                wrong += 1
                charge += cost
                if arch > 400000:
                    branch(n, arch, cost, (a,b,c))
        if end and arch%400000 == 0:
            assert epochs[epoch] == [epoch,400000,f-prev,cond,wrong,charge], (n,cond,wrong,charge)
            print('epoch', *epochs[epoch])
            prev, epoch, cond, wrong, charge = f, epoch+1, 0, 0, 0
    assert arch == 2400000 and epoch==6 and epochs[-1] == [6,0,max(X)-prev,0,0,0]
    assert next(answers,None) is None
    assert all(next(reader,None) is None for reader in tables.values())
    assert stats['events_rows'] == sum(e[4] for e in epochs[1:])
    assert stats['loads_rows'] == stats['path_rows']
    assert epochs[0][3]==int(truth['warm']) and sum(e[3] for e in epochs[1:])==int(truth['measured'])
    for m in range(2):
        hist = Counter(lane[m])
        limit = 8 if m else 16
        print(names[m], 'peak', max(hist), 'cycles_over',sum(v for t,v in hist.items() if t>limit),
              'issues_over',sum((t-limit)*v for t,v in hist.items() if t>limit))
    print('tail', *epochs[-1])
    print('pieces',N, 'instructions',arch, 'register timing pass')
    print('lane waits ALU,LDST',*waits)
    print('measured conditional,wrong,charge',*[sum(e[k] for e in epochs[1:]) for k in (3,4,5)])
    print('path column sums excluding piece index', *totals[1:])
    for key in ['zeroA_other_source','exhaustive_pair_skips','greedy_short_events','greedy_short_ticks']:
        stats[key] += 0
    for key in sorted(stats):
        print(key, stats[key])
    print('All checks passed')


scan()
