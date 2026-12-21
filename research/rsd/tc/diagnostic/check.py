"""Independent oracle from direct examination of the preceding 256 outcomes."""
import argparse
from collections import defaultdict
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path
import struct
import subprocess as sp
import tempfile

STATIC = ("raw", "p2", "p12", "marker", "count")
ALL = STATIC + ("loop_raw", "loop_p12")
PERIODS = (1, 2, 3, 4, 5, 6, 7, 8, 12)
LEVELS = (12, 22, 30, 64, 96, 128, 157, 192, 256, 320)


def expected():
    for p in PERIODS:
        copies = {3, 4, 8, 16} | {(c+1)//p + d for c, d in product(LEVELS, range(-1, 3))}
        for tail in range(1, 3 if p >= 5 else 2):
            for a, b in ("NT", "TN"):
                word = a*(p-tail)+b*tail
                for m, pcs, offset in product(sorted(copies), sorted({1, p}), range(8)):
                    if m >= 3:
                        yield p, word, m*p-1, pcs, 8192 + 1028*offset, max(32, (299+m*p)//(m*p))


def ones(k):
    return (1 << k)-1


def length(h, p, cap):
    failures = (h ^ (h >> p)) & ones(cap-p)
    return cap if failures == 0 else p + (failures & -failures).bit_length()-1


def direct(h, p, marker=False):
    span = length(h, p, 157)
    if span < 22:
        return h & ones(30)
    pattern = ((h & ones(p)) * sum(1 << i for i in range(0, 30, p))) & ones(30)
    if span < 30:
        return (h & ones(29)) | ((~pattern) & (1 << 29))
    return pattern if marker else pattern ^ ((157-span) << 22)


def episode(word, n):
    bits = [int(c == "T") for c in word] * ((n+1)//len(word))
    bits[-1] ^= 1
    return bits


@lru_cache(None)
def oracle(word, n, pcs):
    bits = episode(word, n)
    h = 0
    for y in bits*((255+len(bits))//len(bits)):
        h = ((h << 1) | y) & ones(256)
    start = h
    counters = [defaultdict(lambda: [0, 0]) for _ in STATIC]
    for i, y in enumerate(bits):
        fixed = (h & ones(22)) | ((length(h, 1, 256)-1) << 22)
        keys = (h & ones(30), direct(h, 2), direct(h, 12), direct(h, 12, True), fixed)
        for c, key in zip(counters, keys, strict=True):
            c[i % pcs, key][y] += 1
        h = ((h << 1) | y) & ones(256)
    assert h == start
    return tuple(sum(min(v) for v in c.values()) for c in counters)


def summarize(path):
    groups = defaultdict(list)
    samples = []
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 14400
    for key, item in zip(expected(), rows, strict=True):
        p, word, n, pcs, base, warm = key
        assert tuple(item.values())[:6] == tuple(map(str, key))
        oracle_row = tuple(int(item["best_"+m]) for m in STATIC)
        assert oracle_row == oracle(word, n, pcs)
        caps = (30, 157 if 2 % p == 0 else 30, 157 if 12 % p == 0 else 30, 30, 256 if p == 1 else 22)
        assert oracle_row == tuple(int(n >= c+p) for c in caps)
        for model in ALL:
            assert 0 <= int(item["exit_"+model]) <= min(64, int(item["errors_"+model]))
            assert int(item["errors_"+model]) <= (n+1)*64
        band = "short" if n < 30+p else ("middle" if n < 157+p else "long")
        category = ("constant" if p == 1 else "alternating" if p == 2 else
                    "divisor" if 12 % p == 0 else "unsupported")
        groups[category, pcs == 1, band].append(item)
        if base == 8192 and word == "N"*(p-1)+"T" and (97//p)*p == n+1:
            samples.append(item)
    print("Validated", len(rows), "trials and", oracle.cache_info().currsize, "exact lookup oracles.")
    print("Measured events per learner", sum((int(r["n"])+1)*64 for r in rows))
    output = []
    for (category, single, band), cases in groups.items():
        row = dict(pattern=category, layout="one" if single else "split", band=band, trials=len(cases),
                   episodes=64*len(cases), branches=64*sum(int(r["n"])+1 for r in cases))
        for k in ("errors_", "exit_"):
            for model in ALL:
                row[k+model] = sum(int(r[k+model]) for r in cases)
        for k in STATIC:
            row["best_"+k] = 64*sum(int(r["best_"+k]) for r in cases)
        for k in ("raw", "p2", "marker", "count", "loop_raw"):
            deltas = [int(r["errors_p12"])-int(r["errors_"+k]) for r in cases]
            row["wins_vs_"+k] = sum(x < 0 for x in deltas)
            row["ties_vs_"+k] = deltas.count(0)
            row["losses_vs_"+k] = sum(x > 0 for x in deltas)
        output.append(row)
    with path.with_name("summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, list(output[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(output)
    return samples


def anchors(exe, samples):
    # Compare the original E28 executable's row-64, delay-zero observations.
    assert len(samples) == 17
    with tempfile.TemporaryDirectory() as tmp:
        files, expected = [], {}
        for i, row in enumerate(samples):
            name = str(i)
            base, pcs, n, warm = (int(row[k]) for k in ("base", "pcs", "n", "warm"))
            path = Path(tmp)/(name+".br")
            files.append(path)
            bits = episode(row["word"], n)
            # Keep the episode count and set positions so the first measured event is at 1,000,001.
            start = 1_000_000-len(bits)*warm
            with path.open("wb") as f:
                for j, y in enumerate(bits*(warm+64)):
                    f.write(struct.pack("<IIB", base+4*(j % pcs), start+j+1, y))
            expected[name] = row
        out = sp.check_output([exe, "1000000", *files], text=True)
        hits = 0
        for r in csv.DictReader(out.splitlines()):
            model = {"30": "raw", "31": "p2", "35": "count"}.get(r["mode"])
            if model and r["bits"] == "4096" and r["delay"] == "0":
                item = expected[r["program"]]
                assert int(r["count"]) == 64*(int(item["n"])+1)
                assert r["tage"] == item["errors_"+model]
                if model == "raw":
                    assert r["loop"] == item["errors_loop_raw"]
                hits += 1
        assert hits == 51
        print("Matched 51 unmodified E28 TAGE observations and 17 loop controls.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("--e28", type=Path)
    a = ap.parse_args()
    s = summarize(a.data)
    if a.e28:
        anchors(a.e28, s)
