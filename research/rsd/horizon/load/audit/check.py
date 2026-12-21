"""Cross-check exact direct load predicates on committed RV32 streams, no timing."""
import csv, hashlib, struct, sys
from collections import Counter
from pathlib import Path

def audit(meta, batch, logs):
    name = meta["program"]
    log = (logs / (name + ".log")).read_text().splitlines()
    assert log[-1].startswith("OBS ")
    obs = {k:int(v) for k,v in (s.split("=") for s in log[-1].split()[1:])}
    misses, sites = {}, {}
    for line in log:
        if line.startswith("MISS "):
            i, pc, cycle = map(int, line.split()[1:])
            assert i not in misses and 0 < cycle <= obs['cycles']
            misses[i] = pc
        if line.startswith("SITE "):
            pc, count, taken, errors, target = map(int, line.split()[1:])
            assert pc not in sites
            sites[pc] = [count, taken, errors]
    assert len(misses) == obs["errors"]
    data = (batch / (name + ".trace")).read_bytes()
    assert len(data) == 24 * obs["retired"] == 24 * int(meta["instructions"])
    assert hashlib.sha256(data).hexdigest() == meta["trace_sha256"]
    regs = [0] * 32
    writers = [None] * 32
    latest = [-1] * 32
    epoch, learned, load_cache = {}, {}, {}
    def version(addr, size):
        return max(epoch.get((addr+k)&0xffffffff,-1) for k in range(size))
    n = Counter()
    for i, (pc, op, nxt, dest, value, flags) in enumerate(struct.iter_unpack("<6I",data)):
        x, y, f, code = (op>>15)&31, (op>>20)&31, (op>>12)&7, op&127
        assert bool(flags&1) == (code==99)
        producer = None
        if code == 3:
            size = 1 << (f&3)
            addr = (regs[x] + (op>>20) - ((op>>31)<<12)) & 0xffffffff
            producer = (i,pc,addr,size,version(addr,size),value)
        elif code == 35:
            address = regs[x] + (op>>25)*32 + ((op>>7)&31) - ((op>>31)<<12)
            for k in range(1<<f):
                epoch[(address+k)&0xffffffff] = i
        elif code == 99:
            a,b = regs[x],regs[y]
            taken = {0:a==b,1:a!=b,4:(a^2**31)<(b^2**31),5:(a^2**31)>=(b^2**31),6:a<b,7:a>=b}[f]
            assert taken == bool(flags&2)
            miss = i in misses
            if miss:
                assert misses.pop(i) == pc
            s = sites[pc]
            s[0] -= 1
            s[1] -= taken
            s[2] -= miss
            n["branches"] += 1
            options = [(writers[r],-side) for side,r in enumerate((x,y)) if writers[r] and i-writers[r][0]<=32]
            if options:
                n["eligible"] += 1
                n["eligible_misses"] += miss
                n["both"] += len(options)==2
                n["same_reg"] += x==y
                (src, lpc, addr, size, version_at_load, val),side = max(options)
                assert val == (b if side else a)
                key = (pc, lpc, side, addr, a if side else b)
                current = version(addr,size)
                stale = current != version_at_load
                n["store_after_load"] += stale
                base = key[:-1]
                cached = load_cache.get(base)
                value_hit = cached is not None and cached[0] == current and not stale
                if value_hit:
                    assert cached[1] == val
                    n["value_hits"] += 1
                    n["avoided_value"] += miss
                if not stale:
                    load_cache[base] = (current, val)
                if key in learned:
                    old_ver, old_val, old_pred, first = learned[key]
                    if old_ver == version_at_load:
                        assert old_val == val and old_pred == taken
                        n["valid_at_load"] += 1
                        n["avoided_at_load"] += miss
                        n["train_by_load"] += first<src
                        n["avoided_train_by_load"] += miss and first<src
                        n["avoided_both_by_order"] += miss and first<src and latest[x if side else y]<src
                        if not stale:
                            assert value_hit
                            n["valid_at_branch"] += 1
                            n["avoided_at_branch"] += miss
                    else:
                        n["old_invalidated"] += 1
                if not stale:
                    if key not in learned or learned[key][0] != current:
                        learned[key] = (current, val, taken, i)
        if dest:
            regs[dest] = value
            writers[dest] = producer
            latest[dest] = i
    assert not misses and all(v==[0,0,0] for v in sites.values())
    assert n['branches'] == obs["cond"] == int(meta['conditional'])
    return [name, obs["retired"], obs["errors"]] + [n[k] for k in keys]

if __name__ == "__main__":
    root = Path(sys.argv[1])
    keys = "branches eligible eligible_misses both same_reg store_after_load old_invalidated valid_at_load avoided_at_load valid_at_branch avoided_at_branch train_by_load avoided_train_by_load avoided_both_by_order value_hits avoided_value".split()
    w = csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["program","retired","errors"]+keys)
    batch = root/'apps/batch'
    for m in csv.DictReader((batch/'manifest.csv').open()):
        w.writerow(audit(m,batch,root/'dynamic'))
