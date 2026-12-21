#!/usr/bin/env python3
"""Validate results.csv against the factorial CSV and the parameter sweep, then
print/write paired comparisons (comparisons.csv)."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FACTORIAL = ROOT / "results_new" / "sgf_factorial_ablation.csv"
SWEEP = ROOT / "results_new" / "parameter_sweep_study" / "raw_results.json"
# Workloads whose published self-check/status word is non-zero (see report caveats).
PASSING = ["bench_branch_heavy", "coremark", "aha-mont64", "crc32", "edn"]
FIELDS = ("cycles", "instructions", "branches", "mispredictions")


def load():
    rows = list(csv.DictReader(open(HERE / "results.csv")))
    data = {}
    for r in rows:
        data[(r["benchmark"], int(r["stage"]), r["arm"])] = r
    return rows, data


def validate(data) -> list[str]:
    notes = []
    fac = list(csv.DictReader(open(FACTORIAL)))
    n = mism = 0
    for f in fac:
        for arm in (f["variant"], f["variant"] + "_new"):
            if f["variant"] == "C" or (f["benchmark"], int(f["stage"]), arm) not in data:
                continue
            r = data[(f["benchmark"], int(f["stage"]), arm)]
            n += 1
            got = (int(r["cycles"]), int(r["instructions"]), int(r["branches"]),
                   int(r["mispredictions"]), int(r["checksum"], 16))
            exp = (int(f["cycles"]), int(f["retired_instructions"]), int(f["conditional_branches"]),
                   int(f["mispredictions"]), int(f["checksum"], 16))
            if got != exp:
                mism += 1
                notes.append(f"FACTORIAL MISMATCH {f['benchmark']} {f['stage']} {arm}: {got} vs {exp}")
    notes.append(f"factorial reproduction: {n - mism}/{n} rows exact (A,B,D and A_new,B_new,D_new)")
    sweep = json.load(open(SWEEP))
    n = mism = 0
    for s in sweep:
        if s["pht_depth"] != 64 or s["btb_depth"] != 32 or s["history_bits"] not in (2, 4, 5):
            continue
        arm = ("A_h" if s["design"] == "baseline" else "D_h") + str(s["history_bits"])
        key = (s["benchmark"], s["stage"], arm)
        if key not in data:
            continue
        r = data[key]
        n += 1
        if (int(r["cycles"]), int(r["mispredictions"])) != (s["cycles"], s["mispredictions"]):
            mism += 1
            notes.append(f"SWEEP MISMATCH {key}: {r['cycles']},{r['mispredictions']} vs {s['cycles']},{s['mispredictions']}")
    notes.append(f"parameter-sweep reproduction (64-entry, history 2/4/5): {n - mism}/{n} rows exact")
    return notes


def geo(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def compare(data, stage, base, cand, benches):
    sp, mr = [], []
    w = t = l = 0
    for b in benches:
        rb, rc = data[(b, stage, base)], data[(b, stage, cand)]
        cb, cc = int(rb["cycles"]), int(rc["cycles"])
        sp.append(cb / cc)
        mr.append(int(rc["mispredictions"]) / int(rb["mispredictions"]))
        w += cc < cb; t += cc == cb; l += cc > cb
    return {"speedup_pct": 100 * (geo(sp) - 1), "mispred_change_pct": 100 * (geo(mr) - 1),
            "wins": w, "ties": t, "losses": l}


COMPARISONS = [
    ("A", "B"), ("A", "D"), ("B", "D"),
    ("B", "D_gate"), ("B", "D_ev1"), ("B", "D_ev2"),
    ("B", "D_fix1"), ("B", "D_fix2"), ("B_ev1", "D_fix1"),
    ("D", "D_gate"), ("D", "D_ev1"), ("D", "D_ev2"), ("D", "D_fix1"), ("D", "D_fix2"),
    ("A", "D_fix1"), ("A", "D_fix2"), ("B", "B_ev1"),
]
for h in (2, 4, 5):
    COMPARISONS += [(f"B_h{h}", f"D_fix2_h{h}"), (f"B_ev1_h{h}", f"D_fix1_h{h}"),
                    (f"B_h{h}", f"D_h{h}")]


def main():
    rows, data = load()
    for line in validate(data):
        print(line)
    allb = sorted({r["benchmark"] for r in rows})
    out = []
    for subset, benches in (("all10", allb), ("passing5", PASSING)):
        for stage in (6, 7, 8):
            for base, cand in COMPARISONS:
                c = compare(data, stage, base, cand, benches)
                out.append({"subset": subset, "stage": stage, "base": base, "cand": cand,
                            **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()}})
            # best-case resolved arm and best fixed speculative arm, chosen by suite geomean vs A
            barms = [a for a in {r["arm"] for r in rows} if a.startswith("B")]
            darms = [a for a in {r["arm"] for r in rows} if a.startswith("D_fix")]
            best_b = max(barms, key=lambda a: compare(data, stage, "A", a, benches)["speedup_pct"])
            best_d = max(darms, key=lambda a: compare(data, stage, "A", a, benches)["speedup_pct"])
            for base, cand in ((best_b, best_d), (best_b, "D_fix1"), (best_b, "D_fix2"), (best_b, "D")):
                c = compare(data, stage, base, cand, benches)
                out.append({"subset": subset, "stage": stage, "base": base + "*best", "cand": cand,
                            **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()}})
    with open(HERE / "comparisons.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for o in out:
        print(f"{o['subset']:8} {o['stage']} {o['base']:>14} -> {o['cand']:<12} "
              f"cycles {o['speedup_pct']:+7.3f}%  mispred {o['mispred_change_pct']:+7.2f}%  "
              f"W/T/L {o['wins']}/{o['ties']}/{o['losses']}")


if __name__ == "__main__":
    main()
