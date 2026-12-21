"""Rebuild TC results from archived job files using only the Python standard library."""
from argparse import ArgumentParser
import csv
from collections import defaultdict
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import re
import tarfile

HERE = Path(__file__).resolve().parent
RSD = HERE.parents[1]
TC = HERE.parent
FILES = ("code.sha256", "reg.out.hex", "serial.out.txt", "sim.log")
COMMON = "ct30 ct31 ct32 ct35 ct36 ct38 ct39 cl30 cl31 lp30 lp31 lp38".split()
CONTROLS = "ct30 ct31 ct35 ct36 ct37 cl30 cl31".split()
GRID = {"dev": COMMON + ["ct40", "ct41"], "eight": COMMON + ["ct40", "ct41"],
        "new": COMMON, "rtldev": ["ct38"], "rtleight": ["ct38"], "rtlnew": ["ct30", "ct38"]}
POSTHOC = {"extra_dev": ["cl38"], "extra_eight": ["cl38"], "extra_new": ["cl38", "ct41"]}
TABLE = {"1": "ct", "4": "cl", "8": "lp"}
SCALARS = {"Elapsed cycles": "cycles", "Num of committed RISC-V-ops": "instructions",
           "Num of branch prediction misses": "branch_recoveries",
           "Num of branch prediction misses detected on decode": "decode_flushes",
           "Num of memory dependency prediction misses": "memory_recoveries"}
VECTORS = {
    "RETIRE_STATS": "conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched",
    "SERVICE_STATS": "accepted serviced pending peak overflow queued provider_changed provider_skipped",
    "HYBRID_STATS": "updates disagreements global_correct",
    "MODEL_EVENTS": "reads writes",
}
SITE = re.compile(rb"SITE (\d+) (\d+) ([01]) ([01])")


def read_csv(path):
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert rows and len(set(reader.fieldnames)) == len(reader.fieldnames), path
    assert all(None not in r and None not in r.values() for r in rows), path
    return rows


def references():
    refs, sets, streams = {}, defaultdict(list), {}
    groups = [("dev", "holdout", "e12/branch_holdout.csv"),
              ("dev", "workloads", "e12/branch_reference.csv"),
              ("dev", "extended", "extended/branches.csv"),
              ("eight", "unseen", "unseen/branches.csv"),
              ("new", "tc/unseen", "tc/unseen/branches.csv")]
    for group, folder, counts in groups:
        branches = read_csv(RSD/counts)
        by_name = {r["program"]: r for r in branches}
        assert len(branches) == len(by_name)
        for row in read_csv(RSD/folder/"reference.csv"):
            name = row["program"]
            assert name not in refs
            b = by_name.pop(name)
            regs = [int(x, 16) for x in row["x0_through_x31"].split()]
            assert len(regs) == 32 and regs[0] == 0 and regs[10] == int(row["a0"], 16) == 0x600d0001
            assert int(row["corrupt_a0"], 16) == 0 and row["instructions"] == b["instructions"]
            refs[name] = (regs + [0x1004] + [0]*32, b)
            sets[group].append(name)
        assert not by_name
    for row in read_csv(TC/"unseen/audit.csv"):
        name = row["program"]
        b = refs[name][1]
        assert name in sets["new"] and name not in streams
        assert all(row[k] == b[k] for k in ("instructions", "conditional", "jal_before_goal", "jalr_before_goal"))
        streams[name] = row["pc_outcome_sha256"]
    assert len(refs) == len({b["sha256"] for _, b in refs.values()}) == 37
    assert [len(sets[g]) for g in ("dev", "eight", "new")] == [18, 8, 11] and len(streams) == 11
    return refs, sets, streams


def jobs(programs, grid):
    return [p+"_"+c for p in programs for c in grid]


def key(row):
    return row["program"]+"_"+row["model"]+row["mode"]


def same(a, b, job):
    if a != b:
        delta = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
        raise AssertionError((job, delta))


@contextmanager
def archive(path):
    # Require exactly four regular files per expected job in the declared order.
    with tarfile.open(path, "r|xz", bufsize=8192) as src:
        def load(job):
            out = []
            for filename in FILES:
                member = src.next()
                assert member and member.isfile() and member.name == job+"/"+filename, (path, job, filename)
                with src.extractfile(member) as f:
                    out.append(f.read())
                assert len(out[-1]) == member.size
            return out
        yield load
        assert src.next() is None, (path, "unexpected archive member")


def parse(job, raw, refs, rtl, legacy=False):
    name = job.rsplit("_", 1)[0]
    digest, registers, serial, log = raw
    expected, counts = refs[name]
    assert digest == (counts["sha256"]+"  code.hex\n").encode(), (job, "image")
    assert [int(x, 16) for x in registers.split()] == expected, (job, "registers")
    assert not serial, (job, "serial")
    assert not any(x in log for x in (b"Assertion failed", b"%Error", b"prediction mismatch", b"$fatal")), job
    normal, h = [], sha256()
    sites = wrong = 0
    comparisons = None
    for line in log.splitlines():
        if line.startswith(b"SITE"):
            assert rtl
            pc, history, pred, actual = SITE.fullmatch(line).groups()
            assert int(history) < (1 << 30) and 0x1000 <= int(pc) < 65536 and not (int(pc) & 3), job
            h.update(pc + b" " + actual + b"\n")
            sites += 1
            wrong += pred != actual
        elif line.startswith(b"E24_COUNTS"):
            assert rtl and comparisons is None
            comparisons = int(re.fullmatch(rb"E24_COUNTS (\d+)", line)[1])
        elif not line.startswith(b"- "):
            normal.append(line)
    head = normal[:7]
    assert head[1:] == [b"PROBE bits 10 reread 0", b"E12 1 0", b"JUMP 2", b"HYBRID 0",
                        b"SETTING -1 455 0", b"MDMODE 0 PRESET -1 -1 -1 -1"], job
    mode, kind = re.fullmatch(r"E22 (\d+) (\d+)", head[0].decode()).groups()
    row = dict(program=name, model=TABLE[kind], mode=mode, sweep="0", sha256=counts["sha256"])
    assert key(row) == job
    # Preserve all deterministic log lines for cross-build matching.
    view = b"\n".join(normal)
    summary = b"\n".join(normal[-40:]).decode()
    for event in (b"Simulation result: pc_goal", b"PC reached PC_GOAL: 80001004",
                  b"TAGSTATS 1 0 0 0", b"ERASED 0"):
        assert normal.count(event) == 1, (job, event)

    def one(pattern):
        matches = re.findall("^"+pattern+"$", summary, re.M)
        assert len(matches) == 1, (job, pattern, matches)
        return matches[0]

    def vector(k, n):
        values = one(k+r" (\d+(?: \d+)*)").split()
        assert len(values) == n, (job, k)
        return values

    for label, field in SCALARS.items():
        row[field] = one(re.escape(label)+r": +(\d+)")
    for tag, names in VECTORS.items():
        columns = names.split()
        row.update(zip(columns, vector(tag, len(columns)), strict=True))
    for k in ("instructions", "conditional"):
        assert row[k] == counts[k], (job, k)
    ints = {k: int(v) for k, v in row.items() if k not in ("program", "model", "sha256")}
    assert ints["jumps_before_goal"] == int(counts["jal_before_goal"]) + int(counts["jalr_before_goal"])
    assert ints["reads"] == 2*ints["cycles"] and ints["writes"] == ints["serviced"]
    assert ints["accepted"] == ints["serviced"] + ints["pending"]
    assert not any(ints[k] for k in ("unmatched", "overflow", "updates", "disagreements", "global_correct"))
    assert 0 <= ints["direction_miss"] <= ints["conditional"] and ints["pending"] <= ints["peak"]
    writes, diff, cross, queued = map(int, one(r"UPDATES (\d+) DIFF (\d+) CROSS (\d+) QUEUED (\d+)"))
    assert writes == ints["writes"] and queued == ints["queued"] and cross <= diff <= writes, job
    assert int(one(r"Num of committed micro-ops: +(\d+)")) >= ints["instructions"]
    assert abs(float(one(r"IPC \(RISC-V instruction\): +(\d+\.\d+)")) - ints["instructions"]/ints["cycles"]) < 0.000001
    spec = list(map(int, vector("SPEC_LOOP", 5)))
    assert row["model"] == "cl" or not any(spec)
    if not legacy:
        local = list(map(int, vector("LOCAL", 7)))
        if row["model"] == "lp":
            assert local[0] == ints["reads"] and local[0] >= local[1] >= local[2] >= local[3]
        else:
            assert not any(local)
            view = view.replace(b"\nLOCAL 0 0 0 0 0 0 0\n", b"\n")
    if rtl:
        assert comparisons == ints["reads"] and sites == ints["conditional"] and wrong == ints["direction_miss"], job
    return row, sha256(view).hexdigest(), h.hexdigest() if rtl else None


def legacy(refs, sets, streams):
    old = {}
    # The E27 archive includes ct37. It has no corresponding new setting.
    with archive(RSD/"e27/records.tar.xz") as load:
        for group, stage in (("eight", "guardNew"), ("dev", "guardDev")):
            rows = read_csv(RSD/"e27"/(stage+".csv"))
            assert list(map(key, rows)) == jobs(sets[group], CONTROLS)
            for original in rows:
                job = key(original)
                result = parse(job, load(stage+"/"+job), refs, False, legacy=True)
                same(result[0], original, job)
                old[job] = result
    # Both E29 reference directions must give the same architectural path.
    with tarfile.open(RSD/"e29/records.tar.xz", "r|xz", bufsize=8192) as src:
        needed = {stage+"/"+k for stage, group in (("hardDev", "dev"), ("hardNew", "eight"))
                  for k in jobs(sets[group], ["ct30", "ct31"])}
        material = {}
        for f in src:
            prefix, filename = f.name.rsplit("/", 1)
            if prefix.split("/")[0] not in ("hardDev", "hardNew"):
                continue
            assert f.isfile() and prefix in needed and filename == FILES[len(material)]
            material[filename] = src.extractfile(f).read()
            if len(material) == 4:
                job = prefix.split("/")[1]
                row, log, stream = parse(job, list(material.values()), refs, True, legacy=True)
                same(row, old[job][0], job)
                assert log == old[job][1]
                assert streams.setdefault(row["program"], stream) == stream
                needed.remove(prefix)
                material.clear()
        assert not needed and not material and len(streams) == 37
    return old


def run(directory, scratch=None, primary_only=False):
    refs, sets, streams = references()
    old = legacy(refs, sets, streams)
    print("Prior evidence checked against 182 E27 jobs and 52 E29 hardware paths.", flush=True)
    dpi, total, prev, pairs, lanes, sites = {}, 0, 0, 0, 0, 0
    groups = GRID if primary_only else {**GRID, **POSTHOC}
    for group, grid in groups.items():
        if group == "extra_dev":
            print("Post-hoc extensions, outside the primary 544-job grid", flush=True)
        rtl = group.startswith("rtl")
        expected = jobs(sets[group.removeprefix("rtl").removeprefix("extra_")], grid)
        rows = []

        def inspect(job, raw, claim=None):
            nonlocal total, prev, pairs, lanes, sites
            row, log, stream = parse(job, raw, refs, rtl)
            if claim is not None:
                same(row, claim, job)
            if rtl:
                assert streams[row["program"]] == stream, (group, job, "branch trace")
                lanes += int(row["reads"])
                sites += int(row["conditional"])
                if job in dpi:
                    same(row, dpi[job][0], job)
                    assert log == dpi[job][1], (job, "RTL/DPI log")
                    pairs += 1
                else:
                    assert scratch is not None
            else:
                assert job not in dpi
                dpi[job] = (row, log)
                if job in old:
                    same(row, old[job][0], job)
                    assert log == old[job][1], (job, "E27 log")
                    prev += 1
            rows.append(row)
            total += 1

        use_archive = ((directory/(group+".csv")).is_file()
                       and (directory/(group+".tar.xz")).is_file())
        if scratch and not use_archive:
            for job in expected:
                folder = scratch/group/job
                if not all((folder/p).is_file() for p in FILES[1:]):
                    continue
                image = sha256((folder/"code.hex").read_bytes()).hexdigest()
                raw = [(image+"  code.hex\n").encode()] + [(folder/f).read_bytes() for f in FILES[1:]]
                if b"TAGSTATS" not in raw[-1]:
                    continue
                inspect(job, raw)
        else:
            claims = read_csv(directory/(group+".csv"))
            assert list(map(key, claims)) == expected, (group, "incomplete, duplicate or reordered grid")
            with archive(directory/(group+".tar.xz")) as load:
                for job, claim in zip(expected, claims, strict=True):
                    inspect(job, load(job), claim)
        print(f"{group:11} {len(rows):3}/{len(expected):3} jobs  "
              f"{sum(int(r['instructions']) for r in rows):12,d} instructions  "
              f"{sum(int(r['conditional']) for r in rows):11,d} conditionals", flush=True)
    if not scratch:
        n = 544 if primary_only else 592
        assert (total, len(dpi), prev, pairs) == (n, n-48, 156, 48)
    print(f"{total} job records checked, {prev} E27 exact matches and {pairs} paired RTL/DPI matches.")
    print(f"{lanes:,} RTL lane comparisons and {sites:,} retired conditional PCs and outcomes checked.")
    if scratch:
        print("Partial scratch inspection only. Run without --scratch against the complete archives.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--run", type=Path, default=TC/"run")
    ap.add_argument("--scratch", type=Path, help="Fall back to completed live jobs for missing archives. No completeness claim")
    ap.add_argument("--primary-only", action="store_true", help="Check the six original grids only")
    a = ap.parse_args()
    run(a.run, a.scratch, a.primary_only)
