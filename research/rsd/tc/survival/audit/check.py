"""Independent replay of all short-bank lifecycle events, directory matches and signs."""
from pathlib import Path
from collections import defaultdict
import argparse
import csv
import io
import hashlib
import os
import subprocess
import sys
import tarfile
import tempfile

if not __debug__:
    raise SystemExit("Run with assertions enabled")
HERE = Path(__file__).resolve().parent
CROSS = HERE.parents[1]/"cross"
sys.path.insert(0, str(HERE.parent))
import readlogs

MODES = ("exit", "repeat", "older", "tag", "row")
STRATEGIES = ("shadow", "all", "shadow_longest", "all_longest", "slot_longest")
LIFE = ("updates regular allocated replaced unused same_tag live live_unused provider implicit "
        "errors overridden beat_alt lost_alt changed_at_train other_owner").split()
DEMAND = ("matches same_pc wrong disagree fix harm overridden override_fix override_harm "
          "same_wrong same_fix same_harm resident_at_train").split()


def original():
    ref = {}
    for group in ("window", "route"):
        with tarfile.open(CROSS/group/"long.tar.xz") as tf:
            for m in tf:
                if m.name in readlogs.names():
                    assert m.name not in ref and m.isfile()
                    ref[m.name] = tf.extractfile(m).read()
    assert sorted(ref) == sorted(readlogs.names()) and len(ref) == 30
    return ref


def service_hashes():
    refs = {}
    with tarfile.open(CROSS/"votes/served.tar.xz", "r|xz") as tf:
        for member in tf:
            assert member.isfile() and member.name not in refs
            refs[member.name] = hashlib.sha256(tf.extractfile(member).read()).digest()
    assert len(refs) == 12
    return refs


def row(exe, name, data, expected, prior):
    program, mode = name[:-4].rsplit("_", 1)
    command = [exe, str(MODES.index(mode))]
    old = exe.parent/"services.log"
    if mode in ("exit", "repeat"):
        command.append(old)
    proc = subprocess.run(command, input=data, check=True, stdout=subprocess.PIPE)
    if len(command) == 3:
        assert hashlib.sha256(old.read_bytes()).digest() == prior.pop(name), name
        old.unlink()
    lines = proc.stdout.splitlines(keepends=True)
    assert b"".join(line[5:] for line in lines if line.startswith(b"orig ")) == expected, name
    assert b"WINDOW %d\n" % MODES.index(mode) in expected
    metrics = {}
    for line in lines:
        if line.startswith(b"orig "):
            continue
        kind, bank, *values = line.decode().split()
        assert kind in ("life", "demand")
        values = list(map(int, values))
        strategy = "life" if kind == "life" else STRATEGIES[values.pop(0)]
        key = (program, mode, 2 << int(bank), strategy)
        assert key not in metrics
        assert len(values) == len(LIFE if kind == "life" else DEMAND)
        metrics[key] = values
    assert len(metrics) == 18
    return metrics


def output(path, columns, rows, write):
    text = io.StringIO()
    f = csv.writer(text, lineterminator="\n")
    f.writerow(columns)
    f.writerows(rows)
    raw = text.getvalue().encode()
    if write:
        path.write_bytes(raw)
    assert path.read_bytes() == raw, path
    print(f"{path.name} verified {len(rows)} rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="directory of original uncompressed simulator logs")
    parser.add_argument("--write", action="store_true", help="regenerate the checked-in tables")
    args = parser.parse_args()
    refs = original()
    prior = service_hashes()
    source = readlogs.logs() if not args.raw else ((n, (args.raw/n).read_bytes()) for n in list(refs))
    rows = {}
    with tempfile.TemporaryDirectory() as work:
        exe = Path(work)/"replay"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O3", "-Wall", "-Wextra",
                        "-o", exe, HERE/"replay.cc"], check=True)
        for name, data in source:
            part = row(exe, name, data, refs.pop(name), prior)
            assert rows.keys().isdisjoint(part)
            rows.update(part)
    assert not refs and not prior and len(rows) == 540
    with (CROSS/"votes/programs.csv").open() as f:
        earlier = list(csv.DictReader(f))
    assert len(earlier) == 36
    for item in earlier:
        key = (item["program"], item["mode"], int(item["width"]), "life")
        for field in ("updates", "regular", "provider", "overridden", "errors"):
            assert int(item[field]) == rows[key][LIFE.index(field)], (field, key)

    life, demand = [], []
    totals = defaultdict(lambda: [0]*len(DEMAND))
    for (program, mode, w, kind), vals in sorted(rows.items()):
        if kind == "life":
            life.append([program, mode, w, *vals])
            continue
        demand.append([program, mode, w, kind, *vals])
        if kind.endswith("_longest"):
            name = (mode, kind[:-8])
            totals[name] = [a+b for a,b in zip(totals[name], vals)]
    assert len(life) == 90 and len(demand) == 450 and len(totals) == 15
    output(HERE/"life.csv", ["program", "mode", "width", *LIFE], life, args.write)
    output(HERE/"demand.csv", ["program", "mode", "width", "directory", *DEMAND], demand, args.write)
    output(HERE/"longest.csv", ["mode", "directory", *DEMAND],
           [[*k, *v] for k,v in sorted(totals.items())], args.write)


if __name__ == "__main__":
    main()
