#!/usr/bin/env python3
"""Validate bpsim against the RTL factorial counts.

Level 1 (rtl replay): each variant's own trace timing, exact RTL predictor semantics.
Level 2 (limit-model bridge): the clean limit model fed the 7-stage trace with RTL-like
settings (gshare:6:6, JAL in history, JAL/JALR drain, per-event trace delay) — quantifies how
much of the RTL A/B/C/D spread the idealised model keeps.
Writes validation_rtl_replay.csv and validation_limit_bridge.csv in this directory.
"""
import csv, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BPSIM = "/tmp/limit_study/bpsim"
TR = Path("/tmp/limit_study/traces")
BENCHES = ["coremark", "bench_branch_heavy", "huffbench", "statemate", "sglib-combined",
           "aha-mont64", "nettle-aes", "crc32", "edn", "matmult-int"]
FLAGS = {"A": (0, 0), "B": (0, 1), "C": (1, 0), "D": (1, 1)}


def meta(b, s, v):
    return dict(kv.split("=") for kv in (TR / f"{b}_{s}{v}.meta").read_text().split())


def replay(args):
    b, s, v = args
    m = meta(b, s, v)
    out = subprocess.run([BPSIM, "rtl", str(TR / f"{b}_{s}{v}.txt"), m["branches"], *map(str, FLAGS[v]), str(s)],
                         capture_output=True, text=True, check=True).stdout
    d = dict(kv.split("=") for kv in out.split())
    return {"benchmark": b, "stage": s, "variant": v, "roi_branches": d["roi_branches"],
            "rtl_mispredictions": m["mispredictions"], "model_mispredictions": d["model_mispredictions"],
            "abs_error": abs(int(d["model_mispredictions"]) - int(m["mispredictions"])),
            "prediction_agreement_pct": f"{100*int(d['prediction_agreement'])/int(d['roi_branches']):.4f}",
            "roi_instructions_ex2": d["roi_instructions"], "minstret": m["minstret"], "cycles": m["cycles"]}


RUNGS = [  # (name, btb, Q, jalhist, jalflush)
    ("as_implemented", 5, 1, 1, 1),
    ("clean_spec_history", 5, 0, 1, 1),
    ("no_btb_gating", 0, 0, 1, 1),
    ("no_jal_in_history", 0, 0, 0, 1),
    ("no_jal_drain", 0, 0, 0, 0),
]


def bridge(args):
    b, s = args
    m = meta(b, s, "D")
    df = 1 if s == 6 else 2
    cfg = "".join(f"t 3 0 1 1 {df} {jf} {jh} gshare:6:6 {v} {btb} {q}\n"
                  for _, btb, q, jh, jf in RUNGS for v in "ABCD")
    out = subprocess.run([BPSIM, "limit", str(TR / f"{b}_{s}D.txt"), m["branches"], str(df)], input=cfg,
                         capture_output=True, text=True, check=True).stdout.strip().splitlines()
    rows, k = [], 0
    for name, *_ in RUNGS:
        for v in "ABCD":
            f = out[k].split(","); k += 1
            rtl = int(meta(b, s, v)["mispredictions"]); rc = int(meta(b, s, v)["cycles"])
            rows.append({"benchmark": b, "stage": s, "rung": name, "variant": v, "rtl_mispredictions": rtl,
                         "model_mispredictions": int(f[12]),
                         "rel_error_vs_rtl_pct": f"{100*(int(f[12])-rtl)/rtl:.3f}",
                         "rtl_cycles": rc, "model_cycles_roi": f[17]})
    return rows


def main():
    rows = list(ThreadPoolExecutor(10).map(replay, [(b, s, v) for s in (6, 7, 8) for v in "ABCD" for b in BENCHES]))
    with open(HERE / "validation_rtl_replay.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    exact = sum(r["abs_error"] == 0 for r in rows)
    print(f"rtl replay: {exact}/{len(rows)} exact; max abs error {max(r['abs_error'] for r in rows)}")
    for r in rows:
        if r["abs_error"]:
            print("  ", r)
    br = [r for rs in ThreadPoolExecutor(10).map(bridge, [(b, s) for s in (6, 7, 8) for b in BENCHES]) for r in rs]
    with open(HERE / "validation_limit_bridge.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(br[0])); w.writeheader(); w.writerows(br)
    for r in br:
        if r["rung"] == "as_implemented":
            print(r["benchmark"], r["stage"], r["variant"], r["rtl_mispredictions"], r["model_mispredictions"], r["rel_error_vs_rtl_pct"], r["rtl_cycles"], r["model_cycles_roi"])


if __name__ == "__main__":
    main()
