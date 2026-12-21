"""Recompute per-event P12 classifications from the paired hardware traces."""
import argparse
from collections import Counter, defaultdict
import hashlib
import lzma
from pathlib import Path

from verify import TC, HERE, archive, read_csv

NAMES = ("boot", "driver", "kernel", "finish")
COUNTS = ("boot_cond", "setup_and_driver_cond", "kernel_cond", "finish_cond")
METRICS = ("retired", "word_changed", "decoded29_mismatch", "raw_misses", "p12_misses", "corrected", "regressed")


def templates():
    # Enumerate all 12-bit strings. The prefix is on the right (newest bits).
    table = {}
    for suffix in range(4096):
        bits = f"{suffix:012b}"
        pattern = int((bits*3)[-30:], 2)
        period = next(k for k in range(1, 13) if bits == (bits[-k:]*12)[-12:] and 12 % k == 0)
        table[pattern & (2**22-1)] = pattern, period
    assert len(table) == 4096
    return table


def observations(raw):
    for line in raw.splitlines():
        if line.startswith(b"SITE "):
            pc, h, pred, y = map(int, line.split()[1:])
            assert pred in (0, 1) and y in (0, 1) and 0 <= h < 2**30
            yield pc, h, pred, y


def main(directory, source):
    lookup = templates()
    regions = memoryview(lzma.decompress((directory/"regions.xz").read_bytes()))
    expected = {}
    for row in read_csv(directory/"attribution.csv"):
        k = (row["program"], row["region"], row["type"], int(row["least_period"]))
        assert k not in expected
        expected[k] = [int(row[f]) for f in METRICS]
    signatures = {r["program"]: r["region_sha256"] for r in read_csv(HERE/"regions.csv")}
    actual = defaultdict(lambda: [0]*len(METRICS))
    with archive(directory/"rtlnew.tar.xz") as load:
        for row in read_csv(TC/"unseen/audit.csv"):
            name = row["program"]
            size = int(row["conditional"])
            labels = bytes(regions[:size])
            regions = regions[size:]
            assert Counter(labels) == {i: int(row[key]) for i, key in enumerate(COUNTS)}
            assert hashlib.sha256(labels).hexdigest() == signatures.pop(name)
            if source:
                assert labels == (source/(name+".phase")).read_bytes()
            old = observations(load(name+"_ct30")[-1])
            new = observations(load(name+"_ct38")[-1])
            digest = hashlib.sha256()
            for (a, x, u, y), (b, h, v, z), phase in zip(old, new, labels, strict=True):
                assert (a, y) == (b, z)
                digest.update(f"{a} {y}\n".encode())
                match = lookup.get(h % (1 << 22))
                if match is None:
                    kind, p, decoded = "ordinary", 0, h
                elif h == match[0]:
                    kind, p, decoded = "saturated", 0, h
                elif (h >> 29) != (match[0] >> 29):
                    kind, p, decoded = "marker", 0, h
                else:
                    kind, p, decoded = "active", match[1], match[0]
                vals = actual[name, NAMES[phase], kind, p]
                vals[0] += 1
                vals[1] += h != x
                vals[2] += (decoded % (1 << 29)) != (x % (1 << 29))
                vals[3] += u != y
                vals[4] += v != y
                vals[5] += u != y and v == y
                vals[6] += v != y and u == y
            assert digest.hexdigest() == row["pc_outcome_sha256"]
    assert not regions and not signatures and actual == expected
    print(f"Matched {len(actual)} attribution rows and all per-event region and PC/outcome digests.")
    print("region", *METRICS)
    for phase in (*NAMES, "total"):
        rows = [v for k, v in actual.items() if phase == "total" or k[1] == phase]
        print(phase, *(sum(col) for col in zip(*rows, strict=True)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", type=Path, default=TC/"run")
    ap.add_argument("--regions", type=Path, help="Also compare newly regenerated phase labels")
    a = ap.parse_args()
    main(a.run, a.regions)
