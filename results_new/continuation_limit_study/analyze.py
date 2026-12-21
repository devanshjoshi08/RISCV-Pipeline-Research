#!/usr/bin/env python3
"""Reduce /tmp/limit_study/sweep_raw.csv to compact result tables in this directory.

Outputs
  scaling_fixed_predictor.csv  pooled B/D/O (and A/C where run) per trace set x scenario x predictor,
                               for all ten workloads and for the self-check-passing subset
  per_workload_bd.csv          per-workload B->D for every scenario x predictor (compact columns)
  equal_storage_best.csv       best stale-history (B) vs best fresh-history (D) design at equal storage
  speedup_grid.csv             CPI/speedup translation of equal_storage_best over penalty and base CPI
  thresholds.csv               smallest penalty at which best-D beats best-B by >=1/3/5 % speed
"""
import csv, math, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = Path("/tmp/limit_study/sweep_raw.csv")
TR = Path("/tmp/limit_study/traces")
SUBSET = {"rtl": {"aha-mont64", "crc32", "edn", "coremark"},           # self-check pass (+ CoreMark, unverified)
          "cva6": {"coremark", "branch_heavy", "huffbench", "statemate", "sglib-combined", "aha-mont64",
                   "nettle-aes", "crc32", "edn", "matmult-int"}}       # all CVA6 builds pass their self-check
BUDGETS = [128, 512, 2048, 8192, 32768, 131072, 524288, 1048576]
PENALTIES = [3, 4, 6, 8, 12, 16, 24, 32]
BASE_CPI = ["rtl", 1.0, 0.5]
KEY_PREDICTORS = {"bimodal:12", "gshare:6:6", "gshare:10:10", "gshare:14:14", "gshare:16:16", "gshare:16:24",
                  "tourn:8:8:12", "tourn:12:12:12", "tage:8:4:6:8:3:24", "tage:10:4:8:9:4:40",
                  "tage:12:6:10:10:4:100", "tage:14:8:12:12:5:300", "tage:14:8:12:12:2:40"}


def load():
    rows = []
    with open(RAW) as f:
        for r in csv.DictReader(f):
            for k in ("bits", "branches", "mispredictions", "instructions"):
                r[k] = int(float(r[k]))
            rows.append(r)
    return rows


def rtl_cpi0():
    """Non-misprediction CPI per workload from the 7-stage D RTL run (4-cycle penalty removed),
    using the true EX2 instruction count of the measured region (not minstret)."""
    out = {}
    for m in TR.glob("*_7D.meta"):
        d = dict(kv.split("=") for kv in m.read_text().split())
        wl = m.name[:-len("_7D.meta")]
        out[wl] = (int(d["cycles"]), int(d["mispredictions"]))
    return out


def main():
    rows = load()
    idx = collections.defaultdict(dict)        # (set, scen, pred) -> policy -> wl -> row
    for r in rows:
        idx[(r["set"], r["scenario"], r["predictor"])].setdefault(r["policy"], {})[r["workload"]] = r
    # bimodal only ran as B; it is policy-invariant
    for k, v in idx.items():
        if k[2].startswith("bimodal"):
            for p in "ADCO":
                v[p] = v["B"]
    instr = {}
    for r in rows:
        instr[(r["set"], r["workload"])] = r["instructions"]

    # ---------------------------------------------------------------- scaling table
    sc_rows, pw_rows = [], []
    for (s, scen, pred), pol in sorted(idx.items()):
        if "B" not in pol or "D" not in pol:
            continue
        wls = sorted(pol["B"])
        for subset_name, wsel in (("all10", wls), ("selfcheck", [w for w in wls if w in SUBSET[s]])):
            I = sum(instr[(s, w)] for w in wsel)
            tot = {p: sum(pol[p][w]["mispredictions"] for w in wsel) for p in pol if all(w in pol[p] for w in wsel)}
            red = lambda a, b: 100 * (tot[a] - tot[b]) / tot[a] if tot.get(a) else float("nan")
            per = [100 * (pol["B"][w]["mispredictions"] - pol["D"][w]["mispredictions"]) / max(pol["B"][w]["mispredictions"], 1)
                   for w in wsel if pol["B"][w]["mispredictions"] >= 100]
            sc_rows.append({
                "set": s, "scenario": scen, "predictor": pred, "bits": pol["B"][wls[0]]["bits"], "workloads": subset_name,
                "mis_A": tot.get("A", ""), "mis_B": tot["B"], "mis_C": tot.get("C", ""), "mis_D": tot["D"], "mis_O": tot.get("O", ""),
                "mpki_B": f"{1000*tot['B']/I:.4f}", "mpki_D": f"{1000*tot['D']/I:.4f}",
                "red_B_to_D_pct": f"{red('B','D'):.3f}", "red_B_to_O_pct": f"{red('B','O'):.3f}" if "O" in tot else "",
                "red_A_to_B_pct": f"{red('A','B'):.3f}" if "A" in tot else "",
                "n_workloads_D_worse_gt1pct": sum(x < -1 for x in per), "n_workloads_D_better_gt1pct": sum(x > 1 for x in per),
                "max_wl_red_pct": f"{max(per):.2f}" if per else "", "min_wl_red_pct": f"{min(per):.2f}" if per else "",
                "mean_unresolved_B": f"{sum(pol['B'][w]['branches']*float(pol['B'][w]['mean_unresolved']) for w in wsel)/max(sum(pol['B'][w]['branches'] for w in wsel),1):.3f}",
                "frac_hist_stale_B": f"{sum(pol['B'][w]['branches']*float(pol['B'][w]['frac_hist_differs']) for w in wsel)/max(sum(pol['B'][w]['branches'] for w in wsel),1):.4f}",
            })
            if subset_name == "all10" and pred in KEY_PREDICTORS:
                for w in wsel:
                    b, d = pol["B"][w]["mispredictions"], pol["D"][w]["mispredictions"]
                    o = pol["O"][w]["mispredictions"] if "O" in pol else ""
                    pw_rows.append({"set": s, "scenario": scen, "predictor": pred, "workload": w,
                                    "mis_B": b, "mis_D": d, "mis_O": o, "instructions": instr[(s, w)],
                                    "red_B_to_D_pct": f"{100*(b-d)/b:.3f}" if b else ""})
    write("scaling_fixed_predictor.csv", sc_rows)
    write("per_workload_bd.csv", pw_rows)

    # ---------------------------------------------------------------- equal storage best
    eq_rows = []
    by_scen = collections.defaultdict(list)
    for r in sc_rows:
        by_scen[(r["set"], r["scenario"], r["workloads"])].append(r)
    for (s, scen, wsub), lst in sorted(by_scen.items()):
        for bud in BUDGETS:
            cand = [r for r in lst if r["bits"] <= bud]
            if not cand:
                continue
            bb = min(cand, key=lambda r: r["mis_B"])
            bd = min(cand, key=lambda r: r["mis_D"])
            bo = min((r for r in cand if r["mis_O"] != ""), key=lambda r: r["mis_O"])
            I = float(bb["mis_B"]) / float(bb["mpki_B"]) * 1000 if float(bb["mpki_B"]) else 1
            eq_rows.append({"set": s, "scenario": scen, "workloads": wsub, "budget_bits": bud,
                            "best_B_predictor": bb["predictor"], "best_B_mis": bb["mis_B"], "best_B_mpki": f"{1000*bb['mis_B']/I:.4f}",
                            "best_D_predictor": bd["predictor"], "best_D_mis": bd["mis_D"], "best_D_mpki": f"{1000*bd['mis_D']/I:.4f}",
                            "best_O_mis": bo["mis_O"],
                            "red_bestB_to_bestD_pct": f"{100*(bb['mis_B']-bd['mis_D'])/bb['mis_B']:.3f}",
                            "instructions": int(I)})
    write("equal_storage_best.csv", eq_rows)

    # ---------------------------------------------------------------- speedup translation
    cpi = rtl_cpi0()
    sp_rows, th_rows = [], []
    for e in eq_rows:
        s, scen, wsub = e["set"], e["scenario"], e["workloads"]
        pol_b = idx[(s, scen, e["best_B_predictor"])]["B"]
        pol_d = idx[(s, scen, e["best_D_predictor"])]["D"]
        wsel = [w for w in pol_b if wsub == "all10" or w in SUBSET[s]]
        for base in BASE_CPI:
            for P in PENALTIES:
                cb = cd = 0.0; logs = []
                for w in wsel:
                    I = instr[(s, w)]
                    if base == "rtl":
                        if s != "rtl" or w not in cpi:
                            continue
                        cyc, mis = cpi[w]
                        c0 = (cyc - 4 * mis) / I
                    else:
                        c0 = base
                    xb = c0 * I + P * pol_b[w]["mispredictions"]
                    xd = c0 * I + P * pol_d[w]["mispredictions"]
                    cb += xb; cd += xd
                    if w not in ("bench_branch_heavy", "branch_heavy"):
                        logs.append(math.log(xb / xd))
                if not cd:
                    continue
                sp_rows.append({"set": s, "scenario": scen, "workloads": wsub, "budget_bits": e["budget_bits"],
                                "base_cpi": base, "penalty": P,
                                "pooled_speedup_pct": f"{100*(cb/cd-1):.3f}",
                                "geomean_speedup_pct_excl_branch_heavy": f"{100*(math.exp(sum(logs)/len(logs))-1):.3f}" if logs else ""})
    write("speedup_grid.csv", sp_rows)
    for key, grp in collections.defaultdict(list, {}).items():
        pass
    grouped = collections.defaultdict(list)
    for r in sp_rows:
        grouped[(r["set"], r["scenario"], r["workloads"], r["budget_bits"], r["base_cpi"])].append(r)
    for k, lst in sorted(grouped.items(), key=lambda kv: tuple(map(str, kv[0]))):
        out = dict(zip(("set", "scenario", "workloads", "budget_bits", "base_cpi"), k))
        for thr in (1, 3, 5):
            ok = [r["penalty"] for r in lst if float(r["pooled_speedup_pct"]) >= thr]
            out[f"min_penalty_for_{thr}pct"] = min(ok) if ok else "none<=32"
        out["speedup_at_P32_pct"] = next(r["pooled_speedup_pct"] for r in lst if r["penalty"] == 32)
        th_rows.append(out)
    write("thresholds.csv", th_rows)

    # ---------------------------------------------------------------- physically consistent design points
    # penalty = predict->resolve latency + 2 front-end cycles; Fmax cost of the SGF logic as a sensitivity.
    DP = [("fpga_softcore_5to7st", "trace", 1.0), ("fpga_softcore_5to7st", "L3", 1.0), ("fpga_softcore_bram_N1", "L3N1", 1.0),
          ("inorder_10plus_st", "L6", 1.0), ("inorder_10plus_st", "L8", 1.0), ("inorder_10plus_bram_N1", "L8N1", 1.0),
          ("inorder_very_deep", "L16", 1.0), ("superscalar_2w", "L8W2", 0.6), ("superscalar_2w", "L16W2", 0.6),
          ("superscalar_2w_bram_N1", "L8N1W2", 0.6), ("superscalar_4w_deep", "L16W4", 0.4), ("superscalar_4w_deep", "L32W4", 0.4)]
    dp_rows = []
    for name, scen, c0 in DP:
        L = {"trace": 3}.get(scen, None) or int(scen[1:].split("N")[0].split("W")[0])
        P = L + 2
        for e in eq_rows:
            if e["scenario"] != scen:
                continue
            mb, md = float(e["best_B_mpki"]), float(e["best_D_mpki"])
            sp = (c0 + mb * P / 1000) / (c0 + md * P / 1000) - 1
            row = {"design_point": name, "set": e["set"], "scenario": scen, "workloads": e["workloads"],
                   "budget_bits": e["budget_bits"], "penalty": P, "base_cpi": c0,
                   "best_B": e["best_B_predictor"], "best_B_mpki": e["best_B_mpki"],
                   "best_D": e["best_D_predictor"], "best_D_mpki": e["best_D_mpki"],
                   "mispred_reduction_pct": e["red_bestB_to_bestD_pct"], "speedup_pct": f"{100*sp:.3f}"}
            for fc in (0.01, 0.03):
                row[f"net_pct_with_{int(fc*100)}pct_fmax_cost"] = f"{100*((1+sp)*(1-fc)-1):.3f}"
            dp_rows.append(row)
    write("design_points.csv", dp_rows)
    print("rows", len(sc_rows), len(eq_rows), len(sp_rows))


def write(name, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
