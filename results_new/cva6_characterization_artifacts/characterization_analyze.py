#!/usr/bin/env python3
"""Aggregate CVA6 SGF characterization events without predictor tuning.

The bin boundaries and primary/secondary views in this file were fixed before
the characterization results were inspected.  The primary view is the C-host
run with independently trained B/C reference predictors.  The B-host run is a
sensitivity check.  A same-active-PHT resolved-history shadow, when present,
is kept as a separate comparison to the custom-core characterization.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, fields
from math import exp, log, sqrt
from pathlib import Path
from typing import Iterable


# Six exact bins correspond to the six stored history bits.  Larger depths are
# pooled because still older outcomes cannot appear explicitly in the GHR.
DEPTH_BINS = ("0", "1", "2", "3", "4", "5", "6+")
# Fixed power-of-two age ranges.  They expose both the short pipeline path and
# arbitrary queue/scoreboard stalls without choosing boundaries from results.
AGE_BINS = ("0-3", "4-7", "8-15", "16-31", "32-63", "64+")


def int_value(value: str) -> int:
    value = value.strip()
    if value.lower().startswith("0x"):
        return int(value, 16)
    if value.lower().startswith("0b"):
        return int(value, 2)
    return int(value)


def bit(value: str, name: str) -> int:
    result = int_value(value)
    if result not in (0, 1):
        raise ValueError(f"{name} is not Boolean: {value!r}")
    return result


def depth_bin(depth: int) -> str:
    return str(depth) if depth < 6 else "6+"


def age_bin(age: int) -> str:
    if age <= 3:
        return "0-3"
    if age <= 7:
        return "4-7"
    if age <= 15:
        return "8-15"
    if age <= 31:
        return "16-31"
    if age <= 63:
        return "32-63"
    return "64+"


def pct(numerator: int | float, denominator: int | float) -> str:
    return f"{100.0 * numerator / denominator:.6f}" if denominator else ""


@dataclass
class Counts:
    predictions: int = 0
    disagreements: int = 0
    b_correct: int = 0
    c_correct: int = 0
    b_wins: int = 0
    c_wins: int = 0
    history_diff: int = 0
    later_killed: int = 0
    host_mispredictions: int = 0
    direction_mispredictions: int = 0
    target_mispredictions: int = 0
    other_mispredictions: int = 0
    age_sum: int = 0
    depth_sum: int = 0

    def add_event(self, event: dict[str, int]) -> None:
        self.predictions += 1
        self.disagreements += event["disagree"]
        self.b_correct += event["b_correct"]
        self.c_correct += event["c_correct"]
        self.b_wins += event["disagree"] * event["b_correct"]
        self.c_wins += event["disagree"] * event["c_correct"]
        self.history_diff += event["history_diff"]
        self.later_killed += event["eventually_killed"]
        self.host_mispredictions += event["host_misprediction"]
        self.direction_mispredictions += event["direction_misprediction"]
        self.target_mispredictions += event["target_misprediction"]
        self.other_mispredictions += event["other_misprediction"]
        self.age_sum += event["age"]
        self.depth_sum += event["unresolved_older"]

    def merge(self, other: "Counts") -> None:
        for field in fields(self):
            setattr(self, field.name, getattr(self, field.name) + getattr(other, field.name))


def count_row(counts: Counts) -> dict[str, str | int]:
    return {
        "resolved_predictions": counts.predictions,
        "disagreements": counts.disagreements,
        "disagreement_pct": pct(counts.disagreements, counts.predictions),
        "b_correct": counts.b_correct,
        "c_correct": counts.c_correct,
        "b_accuracy_pct": pct(counts.b_correct, counts.predictions),
        "c_accuracy_pct": pct(counts.c_correct, counts.predictions),
        "b_wins": counts.b_wins,
        "c_wins": counts.c_wins,
        "b_win_pct_of_disagreements": pct(counts.b_wins, counts.disagreements),
        "c_win_pct_of_disagreements": pct(counts.c_wins, counts.disagreements),
        "history_diff": counts.history_diff,
        "history_diff_pct": pct(counts.history_diff, counts.predictions),
        "later_killed": counts.later_killed,
        "later_killed_pct": pct(counts.later_killed, counts.predictions),
        "host_mispredictions": counts.host_mispredictions,
        "direction_mispredictions": counts.direction_mispredictions,
        "target_mispredictions": counts.target_mispredictions,
        "other_mispredictions": counts.other_mispredictions,
        "mean_age_cycles": f"{counts.age_sum / counts.predictions:.6f}" if counts.predictions else "",
        "mean_unresolved_older": f"{counts.depth_sum / counts.predictions:.6f}" if counts.predictions else "",
    }


def first(row: dict[str, str], names: tuple[str, ...], required: bool = True) -> str:
    for name in names:
        if name in row and row[name] != "":
            return row[name]
    if required:
        raise KeyError(f"missing any of {names}")
    return ""


def normalize_event(row: dict[str, str]) -> tuple[dict[str, int | str], dict[str, int] | None]:
    host = first(row, ("host_variant", "host")).strip().upper()[0]
    if host not in ("B", "C"):
        raise ValueError(f"unknown host variant {host!r}")
    workload = first(row, ("workload", "benchmark")).strip()
    prediction_cycle = int_value(first(row, ("predict_cycle", "prediction_cycle")))
    resolution_cycle = int_value(first(row, ("resolve_cycle", "resolution_cycle")))
    age = int_value(first(row, ("age_cycles", "age", "prediction_to_resolution_age")))
    if age < 0 or resolution_cycle - prediction_cycle != age:
        raise ValueError(f"invalid prediction age in event {row}")
    b_pred = bit(first(row, ("b_pred", "b_prediction")), "b_pred")
    c_pred = bit(first(row, ("c_pred", "c_prediction")), "c_pred")
    actual = bit(first(row, ("actual_taken",)), "actual_taken")
    b_correct = bit(first(row, ("b_correct",)), "b_correct")
    c_correct = bit(first(row, ("c_correct",)), "c_correct")
    disagree_text = first(row, ("disagree",), required=False)
    disagree = bit(disagree_text, "disagree") if disagree_text else int(b_pred != c_pred)
    if b_correct != (b_pred == actual) or c_correct != (c_pred == actual):
        raise ValueError(f"prediction correctness mismatch in event {row}")
    if disagree != (b_pred != c_pred):
        raise ValueError(f"disagreement mismatch in event {row}")
    if disagree and b_correct + c_correct != 1:
        raise ValueError(f"binary disagreement has no unique winner in event {row}")
    killed = bit(first(row, ("eventually_killed", "killed")), "eventually_killed")
    retirement = first(row, ("retirement_ordinal",), required=False)
    if killed and retirement not in ("", "-1", "18446744073709551615"):
        raise ValueError(f"killed event has retirement ordinal in event {row}")
    if not killed and retirement in ("", "-1"):
        raise ValueError(f"retired event lacks retirement ordinal in event {row}")
    update_eligible = bit(first(row, ("update_eligible",)), "update_eligible")
    # The monitor emits addresses with %h and no 0x prefix.
    pc = int(first(row, ("pc",)), 16)
    b_ghr = int_value(first(row, ("b_ghr",)))
    c_ghr = int_value(first(row, ("c_ghr",)))
    history_diff = bit(first(row, ("history_diff",)), "history_diff")
    if history_diff != (b_ghr != c_ghr):
        raise ValueError(f"history-difference mismatch in event {row}")
    b_index = int_value(first(row, ("b_index",)))
    c_index = int_value(first(row, ("c_index",)))
    if b_index != (((pc >> 1) & 0x3F) ^ b_ghr):
        raise ValueError(f"B gshare index mismatch in event {row}")
    if c_index != (((pc >> 1) & 0x3F) ^ c_ghr):
        raise ValueError(f"C gshare index mismatch in event {row}")
    host_miss = bit(first(row, ("host_mispredict", "host_misprediction")), "host_mispredict")
    direction_miss = bit(first(row, ("direction_mispredict", "direction_misprediction")), "direction")
    target_miss = bit(first(row, ("target_mispredict", "target_misprediction")), "target")
    if direction_miss and target_miss:
        raise ValueError(f"miss classes must be mutually exclusive in event {row}")
    other_miss = host_miss and not direction_miss and not target_miss
    expected_host_prediction = b_pred if host == "B" else c_pred
    if direction_miss != (expected_host_prediction != actual):
        raise ValueError(f"host direction-miss mismatch in event {row}")
    event: dict[str, int | str] = {
        "workload": workload,
        "host": host,
        "event_id": first(row, ("event_id",)),
        "sgf_sequence": first(row, ("sgf_sequence",), required=False),
        "age": age,
        "unresolved_older": int_value(first(row, ("unresolved_older",))),
        "b_ghr": b_ghr,
        "c_ghr": c_ghr,
        "history_diff": history_diff,
        "b_counter": int_value(first(row, ("b_counter",))),
        "c_counter": int_value(first(row, ("c_counter",))),
        "b_pred": b_pred,
        "c_pred": c_pred,
        "b_correct": b_correct,
        "c_correct": c_correct,
        "disagree": disagree,
        "eventually_killed": killed,
        "update_eligible": update_eligible,
        "host_misprediction": host_miss,
        "direction_misprediction": direction_miss,
        "target_misprediction": target_miss,
        "other_misprediction": int(other_miss),
    }
    for counter_name in ("b_counter", "c_counter"):
        if not 0 <= int(event[counter_name]) <= 3:
            raise ValueError(f"invalid PHT counter in event {row}")

    # Optional resolved-history lookup into the active C-host PHT.  This is the
    # only comparison directly aligned with the existing custom monitor.
    same_pred_text = first(row, (
        "same_pht_b_pred", "same_pht_resolved_pred", "active_pht_b_pred", "resolved_shadow_pred"
    ), required=False)
    same: dict[str, int] | None = None
    if same_pred_text and host == "C":
        same_pred = bit(same_pred_text, "same_pht_b_pred")
        same_correct_text = first(row, (
            "same_pht_b_correct", "same_pht_resolved_correct", "active_pht_b_correct", "resolved_shadow_correct"
        ), required=False)
        same_correct = bit(same_correct_text, "same_pht_b_correct") if same_correct_text else int(same_pred == actual)
        if same_correct != (same_pred == actual):
            raise ValueError(f"same-PHT correctness mismatch in event {row}")
        same_disagree = int(same_pred != c_pred)
        same = dict(event)  # type: ignore[arg-type]
        same.update({
            "b_pred": same_pred,
            "b_correct": same_correct,
            "disagree": same_disagree,
            "b_counter": int_value(first(row, (
                "same_pht_b_counter", "same_pht_resolved_counter", "active_pht_b_counter", "resolved_shadow_counter"
            ))),
        })
        if not 0 <= same["b_counter"] <= 3:
            raise ValueError(f"invalid same-PHT counter in event {row}")
        same_index = int_value(first(row, ("same_pht_resolved_index",)))
        if same_index != (((pc >> 1) & 0x3F) ^ b_ghr):
            raise ValueError(f"same-PHT gshare index mismatch in event {row}")
    return event, same


def strata(event: dict[str, int | str]) -> Iterable[tuple[str, str]]:
    miss_class = "none"
    if event["direction_misprediction"]:
        miss_class = "direction"
    elif event["target_misprediction"]:
        miss_class = "target"
    elif event["other_misprediction"]:
        miss_class = "other"
    yield "overall", "all"
    yield "unresolved_older", depth_bin(int(event["unresolved_older"]))
    yield "prediction_to_resolution_age", age_bin(int(event["age"]))
    yield "b_counter", f"{int(event['b_counter']):02b}"
    yield "c_counter", f"{int(event['c_counter']):02b}"
    yield "counter_pair", f"{int(event['b_counter']):02b}/{int(event['c_counter']):02b}"
    yield "history_diff", str(event["history_diff"])
    yield "update_eligible", str(event["update_eligible"])
    yield "host_miss_class", miss_class


def pearson(xs: list[float], ys: list[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("correlation needs equal vectors of at least two values")
    x_mean = sum(xs) / len(xs)
    y_mean = sum(ys) / len(ys)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    x_ss = sum((x - x_mean) ** 2 for x in xs)
    y_ss = sum((y - y_mean) ** 2 for y in ys)
    return numerator / sqrt(x_ss * y_ss) if x_ss and y_ss else float("nan")


def ranks(values: list[float]) -> list[float]:
    result = [0.0] * len(values)
    order = sorted(range(len(values)), key=values.__getitem__)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        average_rank = (start + 1 + end) / 2.0
        for position in order[start:end]:
            result[position] = average_rank
        start = end
    return result


def spearman(xs: list[float], ys: list[float]) -> float:
    return pearson(ranks(xs), ranks(ys))


def load_performance(path: Path) -> dict[str, dict[str, str | float | int]]:
    by_workload: dict[str, dict[str, dict[str, str]]] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            workload = row["workload"]
            mode = "C" if row["configuration"].startswith("C_") else "B"
            by_workload.setdefault(workload, {})[mode] = row
    output: dict[str, dict[str, str | float | int]] = {}
    for workload, pair in by_workload.items():
        if set(pair) != {"B", "C"}:
            raise ValueError(f"incomplete performance pair for {workload}")
        b, c = pair["B"], pair["C"]
        for name in ("retired_instructions", "conditional_branches", "architectural_signature"):
            if b[name] != c[name]:
                raise ValueError(f"architectural mismatch for {workload}: {name}")
        if b["architectural_match"].lower() != "yes" or c["architectural_match"].lower() != "yes":
            raise ValueError(f"architectural equivalence did not pass for {workload}")
        output[workload] = {
            "b_cycles": int(b["cycles"]), "c_cycles": int(c["cycles"]),
            "b_mispredictions": int(b["mispredictions"]),
            "c_mispredictions": int(c["mispredictions"]),
            "retired_instructions": int(b["retired_instructions"]),
            "conditional_branches": int(b["conditional_branches"]),
            "architectural_signature": b["architectural_signature"],
            "sgf_speedup": int(b["cycles"]) / int(c["cycles"]),
        }
    return output


def load_custom_totals(path: Path, stage: int = 6) -> dict[str, dict[str, float | int]]:
    output: dict[str, dict[str, float | int]] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if int(row["stage"]) != stage:
                continue
            workload = row["benchmark"]
            if workload == "bench_branch_heavy":
                workload = "branch_heavy"
            disagreements = int(row["differ"])
            c_wins = int(row["sgf_only_correct"])
            output[workload] = {
                "resolved": int(row["resolved"]),
                "disagreements": disagreements,
                "disagreement_pct": float(row["prediction_change_pct"]),
                "c_wins": c_wins,
                "b_wins": int(row["committed_only_correct"]),
                "c_win_pct": 100.0 * c_wins / disagreements if disagreements else float("nan"),
            }
    return output


DETAIL_FIELDS = (
    "scope", "workload", "host_variant", "predictor_comparison", "population",
    "dimension", "bin", *count_row(Counts()).keys(),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("events", nargs="+", type=Path, help="raw event CSV files")
    parser.add_argument("--performance", required=True, type=Path)
    parser.add_argument("--custom-totals", type=Path)
    parser.add_argument("--detail", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    args = parser.parse_args()

    performance = load_performance(args.performance)
    custom = load_custom_totals(args.custom_totals) if args.custom_totals else {}
    aggregates: dict[tuple[str, str, str, str, str], Counts] = {}
    seen: set[tuple[str, str, str]] = set()
    eligible_observed: dict[tuple[str, str], int] = {}

    def add(workload: str, host: str, comparison: str, population: str,
            event: dict[str, int | str]) -> None:
        for dimension, bin_name in strata(event):
            key = (workload, host, comparison, population, f"{dimension}\0{bin_name}")
            aggregates.setdefault(key, Counts()).add_event(event)  # type: ignore[arg-type]

    for event_path in args.events:
        with event_path.open(newline="", encoding="utf-8") as handle:
            for raw in csv.DictReader(handle):
                event, same = normalize_event(raw)
                workload, host = str(event["workload"]), str(event["host"])
                identity = (workload, host, str(event["event_id"]))
                if identity in seen:
                    raise ValueError(f"duplicate characterization event {identity}")
                seen.add(identity)
                if event["update_eligible"]:
                    eligible_observed[(workload, host)] = eligible_observed.get((workload, host), 0) + 1
                population = "later_killed" if event["eventually_killed"] else "retired"
                add(workload, host, "independent_B_vs_C", "all_resolved", event)
                add(workload, host, "independent_B_vs_C", population, event)
                if same is not None:
                    add(workload, host, "same_active_C_PHT", "all_resolved", same)
                    add(workload, host, "same_active_C_PHT", population, same)

    workloads = sorted({key[0] for key in aggregates})
    if set(workloads) != set(performance):
        raise ValueError(f"event/performance workload mismatch: {workloads} vs {sorted(performance)}")
    for workload in workloads:
        for host in ("B", "C"):
            key = (workload, host, "independent_B_vs_C", "all_resolved", "overall\0all")
            if key not in aggregates:
                raise ValueError(f"missing {host}-host events for {workload}")
            observed = eligible_observed.get((workload, host), 0)
            expected = int(performance[workload]["conditional_branches"])
            if observed != expected:
                raise ValueError(f"{workload} {host} events {observed} != predictor updates {expected}")

    detail_rows: list[dict[str, str | int]] = []
    suite: dict[tuple[str, str, str, str], Counts] = {}
    for (workload, host, comparison, population, dimension_bin), counts in sorted(aggregates.items()):
        dimension, bin_name = dimension_bin.split("\0")
        detail_rows.append({
            "scope": "workload", "workload": workload, "host_variant": host,
            "predictor_comparison": comparison, "population": population,
            "dimension": dimension, "bin": bin_name, **count_row(counts),
        })
        suite_key = (host, comparison, population, dimension_bin)
        suite.setdefault(suite_key, Counts()).merge(counts)
    for (host, comparison, population, dimension_bin), counts in sorted(suite.items()):
        dimension, bin_name = dimension_bin.split("\0")
        detail_rows.append({
            "scope": "suite_pooled", "workload": "ALL", "host_variant": host,
            "predictor_comparison": comparison, "population": population,
            "dimension": dimension, "bin": bin_name, **count_row(counts),
        })
    args.detail.parent.mkdir(parents=True, exist_ok=True)
    with args.detail.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=DETAIL_FIELDS)
        writer.writeheader()
        writer.writerows(detail_rows)

    summary_rows: list[dict[str, str | int | float]] = []
    for workload in workloads:
        counts = aggregates[(workload, "C", "independent_B_vs_C", "all_resolved", "overall\0all")]
        same = aggregates.get((workload, "C", "same_active_C_PHT", "all_resolved", "overall\0all"), Counts())
        perf = performance[workload]
        custom_row = custom.get(workload, {})
        summary_rows.append({
            "scope": "workload", "workload": workload, **count_row(counts),
            "same_pht_disagreement_pct": pct(same.disagreements, same.predictions),
            "same_pht_c_win_pct_of_disagreements": pct(same.c_wins, same.disagreements),
            "b_cycles": perf["b_cycles"], "c_cycles": perf["c_cycles"],
            "b_mispredictions": perf["b_mispredictions"], "c_mispredictions": perf["c_mispredictions"],
            "retired_instructions": perf["retired_instructions"],
            "conditional_branches": perf["conditional_branches"],
            "architectural_signature": perf["architectural_signature"],
            "sgf_speedup": f"{float(perf['sgf_speedup']):.9f}",
            "custom_stage6_disagreement_pct": (f"{custom_row['disagreement_pct']:.6f}" if custom_row else ""),
            "custom_stage6_c_win_pct_of_disagreements": (f"{custom_row['c_win_pct']:.6f}" if custom_row else ""),
            "pearson_speedup_vs_disagreement": "", "spearman_speedup_vs_disagreement": "",
            "pearson_speedup_vs_c_win_rate": "", "spearman_speedup_vs_c_win_rate": "",
        })

    primary = [aggregates[(workload, "C", "independent_B_vs_C", "all_resolved", "overall\0all")]
               for workload in workloads]
    speedups = [float(performance[workload]["sgf_speedup"]) for workload in workloads]
    disagreement_rates = [count.disagreements / count.predictions for count in primary]
    if any(count.disagreements == 0 for count in primary):
        raise ValueError("C-win correlation undefined because a workload has zero disagreements")
    c_win_rates = [count.c_wins / count.disagreements for count in primary]
    pooled = Counts()
    pooled_same = Counts()
    for workload in workloads:
        pooled.merge(aggregates[(workload, "C", "independent_B_vs_C", "all_resolved", "overall\0all")])
        same_key = (workload, "C", "same_active_C_PHT", "all_resolved", "overall\0all")
        if same_key in aggregates:
            pooled_same.merge(aggregates[same_key])
    custom_pooled = Counts()
    for row in custom.values():
        custom_pooled.predictions += int(row["resolved"])
        custom_pooled.disagreements += int(row["disagreements"])
        custom_pooled.c_wins += int(row["c_wins"])
        custom_pooled.b_wins += int(row["b_wins"])
    suite_speedup = exp(sum(log(value) for value in speedups) / len(speedups))
    summary_rows.append({
        "scope": "suite_pooled", "workload": "ALL", **count_row(pooled),
        "same_pht_disagreement_pct": pct(pooled_same.disagreements, pooled_same.predictions),
        "same_pht_c_win_pct_of_disagreements": pct(pooled_same.c_wins, pooled_same.disagreements),
        "b_cycles": sum(int(performance[w]["b_cycles"]) for w in workloads),
        "c_cycles": sum(int(performance[w]["c_cycles"]) for w in workloads),
        "b_mispredictions": sum(int(performance[w]["b_mispredictions"]) for w in workloads),
        "c_mispredictions": sum(int(performance[w]["c_mispredictions"]) for w in workloads),
        "retired_instructions": sum(int(performance[w]["retired_instructions"]) for w in workloads),
        "conditional_branches": sum(int(performance[w]["conditional_branches"]) for w in workloads),
        "architectural_signature": "all_matched", "sgf_speedup": f"{suite_speedup:.9f}",
        "custom_stage6_disagreement_pct": pct(custom_pooled.disagreements, custom_pooled.predictions),
        "custom_stage6_c_win_pct_of_disagreements": pct(custom_pooled.c_wins, custom_pooled.disagreements),
        "pearson_speedup_vs_disagreement": (f"{pearson(disagreement_rates, speedups):.9f}" if len(workloads) >= 2 else ""),
        "spearman_speedup_vs_disagreement": (f"{spearman(disagreement_rates, speedups):.9f}" if len(workloads) >= 2 else ""),
        "pearson_speedup_vs_c_win_rate": (f"{pearson(c_win_rates, speedups):.9f}" if len(workloads) >= 2 else ""),
        "spearman_speedup_vs_c_win_rate": (f"{spearman(c_win_rates, speedups):.9f}" if len(workloads) >= 2 else ""),
    })
    summary_fields = list(summary_rows[0])
    with args.summary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=summary_fields)
        writer.writeheader()
        writer.writerows(summary_rows)


if __name__ == "__main__":
    main()
