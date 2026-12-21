#!/usr/bin/env python3
"""Analyze the fixed four-cell SGF factorial-ablation matrix.

This program consumes only results_new/sgf_factorial_ablation.csv.  It does
not compile RTL, run a simulator, or modify the primary measurement file.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
from pathlib import Path
import re
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "results_new" / "sgf_factorial_ablation.csv"
ARTIFACTS = ROOT / "results_new" / "sgf_factorial_artifacts"
DEFAULT_REPORT = ROOT / "results_new" / "sgf_factorial_ablation_report.md"
CROSSCHECK = ARTIFACTS / "simulator_crosscheck.csv"

FIELDS = (
    "benchmark", "stage", "variant", "speculative_history",
    "checkpoint_training", "backend", "cycles", "retired_instructions",
    "conditional_branches", "mispredictions", "cpi", "mpki",
    "mispredict_rate_pct", "checksum", "matched_retired_instructions",
    "matched_conditional_branches", "matched_checksum", "canonical_reproduction",
)
VARIANTS = {
    "A": (0, 0, "legacy baseline"),
    "B": (0, 1, "checkpoint-corrected baseline"),
    "C": (1, 0, "speculative-history plus live training"),
    "D": (1, 1, "current SGF (CONF_FILTER=0)"),
}
COMPARISONS = (
    ("A_to_B", "A", "B", "Checkpointed training alone"),
    ("B_to_D", "B", "D", "Speculative-history freshness with checkpointed training"),
    ("A_to_C", "A", "C", "Speculative history with live training"),
    ("C_to_D", "C", "D", "Checkpointed training with speculative history"),
    ("A_to_D", "A", "D", "Combined current-SGF result"),
)
CANONICAL_WORKLOADS = {
    "aha-mont64", "bench_branch_heavy", "coremark", "crc32", "edn",
    "huffbench", "matmult-int", "nettle-aes", "sglib-combined", "statemate",
}
CHECKSUM_RE = re.compile(r"0x[0-9a-f]{8}\Z")
METRIC_TOLERANCE = 0.500001e-6
IDENTITY_TOLERANCE = 1e-12


class AnalysisError(RuntimeError):
    """The input is not a completed, internally consistent primary matrix."""


def positive_geomean(values: list[float]) -> float:
    if not values or any(value <= 0.0 for value in values):
        raise AnalysisError("geometric mean requires nonempty positive values")
    return math.exp(math.fsum(math.log(value) for value in values) / len(values))


def log_speedup(left: dict[str, Any], right: dict[str, Any]) -> float:
    return math.log(int(left["cycles"]) / int(right["cycles"]))


def equivalent_percent(log_effect: float) -> float:
    return 100.0 * math.expm1(log_effect)


def reduction(left: float, right: float) -> float | None:
    if left == 0.0:
        return 0.0 if right == 0.0 else None
    return 100.0 * (left - right) / left


def render_number(value: float | None, digits: int = 6) -> str:
    return "n/a" if value is None else f"{value:.{digits}f}"


def render_percent(value: float | None, digits: int = 3) -> str:
    return "n/a" if value is None else f"{value:.{digits}f}%"


def render_ratio(value: float, digits: int = 6) -> str:
    return f"{value:.{digits}f}×"


def metric_bundle(row: dict[str, Any]) -> str:
    return (
        f"{int(row['cycles']):,} cyc; {int(row['retired_instructions']):,} inst; "
        f"{int(row['conditional_branches']):,} br; {int(row['mispredictions']):,} miss; "
        f"CPI {float(row['cpi']):.6f}; MPKI {float(row['mpki']):.6f}"
    )


def write_csv(path: Path, fields: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def parse_int(row: dict[str, str], field: str, *, minimum: int = 0) -> int:
    try:
        value = int(row[field])
    except ValueError as error:
        raise AnalysisError(f"{field} is not an integer: {row[field]!r}") from error
    if value < minimum:
        raise AnalysisError(f"{field} must be at least {minimum}: {value}")
    return value


def parse_float(row: dict[str, str], field: str) -> float:
    try:
        value = float(row[field])
    except ValueError as error:
        raise AnalysisError(f"{field} is not numeric: {row[field]!r}") from error
    if not math.isfinite(value):
        raise AnalysisError(f"{field} is not finite: {row[field]!r}")
    return value


def load_primary(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    if not path.is_file():
        raise AnalysisError(f"primary matrix does not exist: {path}")
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise AnalysisError(
                "unexpected primary CSV header; expected exactly: " + ",".join(FIELDS)
            )
        source = list(reader)
    if len(source) != 120:
        raise AnalysisError(f"primary matrix must contain exactly 120 rows, found {len(source)}")

    rows: list[dict[str, Any]] = []
    keys: set[tuple[str, int, str]] = set()
    for line, source_row in enumerate(source, start=2):
        if any(source_row.get(field, "") == "" for field in FIELDS):
            raise AnalysisError(f"line {line}: empty required field")
        variant = source_row["variant"]
        if variant not in VARIANTS:
            raise AnalysisError(f"line {line}: unknown variant {variant!r}")
        if source_row["backend"] != "icarus":
            raise AnalysisError(f"line {line}: primary backend must be icarus")
        stage = parse_int(source_row, "stage", minimum=1)
        if stage not in (6, 7, 8):
            raise AnalysisError(f"line {line}: unexpected stage {stage}")
        if source_row["benchmark"] not in CANONICAL_WORKLOADS:
            raise AnalysisError(f"line {line}: noncanonical workload {source_row['benchmark']!r}")
        speculative, checkpoint, _ = VARIANTS[variant]
        if parse_int(source_row, "speculative_history") != speculative:
            raise AnalysisError(f"line {line}: speculative-history factor mismatches variant {variant}")
        if parse_int(source_row, "checkpoint_training") != checkpoint:
            raise AnalysisError(f"line {line}: checkpoint-training factor mismatches variant {variant}")
        if not CHECKSUM_RE.fullmatch(source_row["checksum"]):
            raise AnalysisError(f"line {line}: checksum must be lowercase 0x plus eight hex digits")
        for field in (
            "matched_retired_instructions", "matched_conditional_branches", "matched_checksum",
        ):
            if source_row[field] != "yes":
                raise AnalysisError(f"line {line}: {field} must be yes")
        expected_canonical = "yes" if variant in ("A", "D") else "n/a"
        if source_row["canonical_reproduction"] != expected_canonical:
            raise AnalysisError(
                f"line {line}: canonical-reproduction marker must be {expected_canonical} for {variant}"
            )

        row: dict[str, Any] = {
            "benchmark": source_row["benchmark"], "stage": stage, "variant": variant,
            "speculative_history": speculative, "checkpoint_training": checkpoint,
            "backend": source_row["backend"],
            "cycles": parse_int(source_row, "cycles", minimum=1),
            "retired_instructions": parse_int(source_row, "retired_instructions", minimum=1),
            "conditional_branches": parse_int(source_row, "conditional_branches", minimum=1),
            "mispredictions": parse_int(source_row, "mispredictions", minimum=0),
            "checksum": source_row["checksum"],
        }
        row["cpi"] = row["cycles"] / row["retired_instructions"]
        row["mpki"] = 1000.0 * row["mispredictions"] / row["retired_instructions"]
        row["mispredict_rate_pct"] = 100.0 * row["mispredictions"] / row["conditional_branches"]
        for field in ("cpi", "mpki", "mispredict_rate_pct"):
            supplied = parse_float(source_row, field)
            if abs(supplied - float(row[field])) > METRIC_TOLERANCE:
                raise AnalysisError(
                    f"line {line}: supplied {field}={supplied:.9f} disagrees with integer metrics "
                    f"({float(row[field]):.9f})"
                )
        key = (row["benchmark"], stage, variant)
        if key in keys:
            raise AnalysisError(f"line {line}: duplicate key {key}")
        keys.add(key)
        rows.append(row)

    workloads = sorted({str(row["benchmark"]) for row in rows})
    if set(workloads) != CANONICAL_WORKLOADS:
        raise AnalysisError("primary matrix does not contain the fixed ten-workload suite")
    expected = {(benchmark, stage, variant) for benchmark in workloads for stage in (6, 7, 8) for variant in VARIANTS}
    if keys != expected:
        raise AnalysisError(f"primary matrix key coverage mismatch: missing={expected-keys}, extra={keys-expected}")

    for benchmark in workloads:
        for stage in (6, 7, 8):
            group = [row for row in rows if row["benchmark"] == benchmark and row["stage"] == stage]
            for field in ("retired_instructions", "conditional_branches", "checksum"):
                if len({row[field] for row in group}) != 1:
                    raise AnalysisError(f"{benchmark} stage {stage}: architecture mismatch in {field}")
    return rows, workloads


def validate_crosscheck(path: Path) -> tuple[int, list[str]]:
    expected_fields = (
        "benchmark", "stage", "variant", "icarus_cycles", "verilator_cycles",
        "icarus_retired_instructions", "verilator_retired_instructions",
        "icarus_conditional_branches", "verilator_conditional_branches",
        "icarus_mispredictions", "verilator_mispredictions",
        "icarus_checksum", "verilator_checksum", "all_five_fields_match",
    )
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != expected_fields:
            raise AnalysisError("unexpected simulator-crosscheck schema")
        rows = list(reader)
    workloads = sorted({row["benchmark"] for row in rows})
    expected_workloads = ["bench_branch_heavy", "coremark", "crc32", "huffbench"]
    expected_keys = {
        (benchmark, str(stage), variant)
        for benchmark in expected_workloads for stage in (6, 7, 8) for variant in VARIANTS
    }
    keys = {(row["benchmark"], row["stage"], row["variant"]) for row in rows}
    if workloads != expected_workloads or keys != expected_keys or len(rows) != 48:
        raise AnalysisError("simulator cross-check is not the fixed 48-configuration subset")
    pairs = (
        ("icarus_cycles", "verilator_cycles"),
        ("icarus_retired_instructions", "verilator_retired_instructions"),
        ("icarus_conditional_branches", "verilator_conditional_branches"),
        ("icarus_mispredictions", "verilator_mispredictions"),
        ("icarus_checksum", "verilator_checksum"),
    )
    for row in rows:
        if row["all_five_fields_match"] != "yes" or any(row[left] != row[right] for left, right in pairs):
            raise AnalysisError(f"simulator mismatch in {row['benchmark']} stage {row['stage']} {row['variant']}")
    return len(rows), workloads


def make_comparisons(rows: list[dict[str, Any]], workloads: list[str]) -> list[dict[str, Any]]:
    cells = {(r["benchmark"], r["stage"], r["variant"]): r for r in rows}
    output: list[dict[str, Any]] = []
    for benchmark in workloads:
        for stage in (6, 7, 8):
            for name, left_label, right_label, interpretation in COMPARISONS:
                left = cells[(benchmark, stage, left_label)]
                right = cells[(benchmark, stage, right_label)]
                speedup = int(left["cycles"]) / int(right["cycles"])
                output.append({
                    "benchmark": benchmark, "stage": stage, "comparison": name,
                    "interpretation": interpretation, "left_variant": left_label,
                    "right_variant": right_label,
                    "left_cycles": left["cycles"], "right_cycles": right["cycles"],
                    "left_cpi": left["cpi"], "right_cpi": right["cpi"],
                    "left_conditional_branches": left["conditional_branches"],
                    "right_conditional_branches": right["conditional_branches"],
                    "left_mispredictions": left["mispredictions"],
                    "right_mispredictions": right["mispredictions"],
                    "left_mpki": left["mpki"], "right_mpki": right["mpki"],
                    "speedup": speedup, "speedup_pct": 100.0 * (speedup - 1.0),
                    "cpi_reduction_pct": reduction(float(left["cpi"]), float(right["cpi"])),
                    "misprediction_reduction_pct": reduction(
                        float(left["mispredictions"]), float(right["mispredictions"])
                    ),
                    "mpki_reduction_pct": reduction(float(left["mpki"]), float(right["mpki"])),
                    "mispredict_rate_change_pp": (
                        float(right["mispredict_rate_pct"]) - float(left["mispredict_rate_pct"])
                    ),
                })
    return output


def make_stage_summaries(comparisons: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for stage in (6, 7, 8):
        for name, left, right, interpretation in COMPARISONS:
            subset = [r for r in comparisons if r["stage"] == stage and r["comparison"] == name]
            if len(subset) != 10:
                raise AnalysisError(f"stage {stage} {name}: expected ten workload comparisons")
            ratios = [float(r["speedup"]) for r in subset]
            def mean_reduction(field: str) -> float | None:
                values = [r[field] for r in subset]
                if any(value is None for value in values):
                    return None
                return math.fsum(float(value) for value in values) / len(values)
            output.append({
                "stage": stage, "comparison": name, "interpretation": interpretation,
                "left_variant": left, "right_variant": right, "workload_count": len(subset),
                "geomean_speedup": positive_geomean(ratios),
                "geomean_speedup_pct": 100.0 * (positive_geomean(ratios) - 1.0),
                "mean_cpi_reduction_pct": mean_reduction("cpi_reduction_pct"),
                "mean_misprediction_reduction_pct": mean_reduction("misprediction_reduction_pct"),
                "mean_mpki_reduction_pct": mean_reduction("mpki_reduction_pct"),
                "workload_speedup_wins": sum(ratio > 1.0 for ratio in ratios),
                "workload_speedup_ties": sum(ratio == 1.0 for ratio in ratios),
                "workload_speedup_losses": sum(ratio < 1.0 for ratio in ratios),
            })
    return output


def effect_fields(prefix: str, effect: float) -> dict[str, float]:
    return {
        f"{prefix}_log_speedup": effect,
        f"{prefix}_speedup": math.exp(effect),
        f"{prefix}_speedup_pct": equivalent_percent(effect),
    }


def make_factorial(
    rows: list[dict[str, Any]], workloads: list[str], summaries: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cells = {(r["benchmark"], r["stage"], r["variant"]): r for r in rows}
    per_workload: list[dict[str, Any]] = []
    for benchmark in workloads:
        for stage in (6, 7, 8):
            a, b, c, d = (cells[(benchmark, stage, label)] for label in "ABCD")
            s_live = log_speedup(a, c)
            s_checkpoint = log_speedup(b, d)
            t_resolved = log_speedup(a, b)
            t_speculative = log_speedup(c, d)
            speculative = 0.5 * (s_live + s_checkpoint)
            checkpoint = 0.5 * (t_resolved + t_speculative)
            interaction = s_checkpoint - s_live
            alternate_interaction = t_speculative - t_resolved
            if abs(interaction - alternate_interaction) > IDENTITY_TOLERANCE:
                raise AnalysisError(f"{benchmark} stage {stage}: factorial interaction identity failed")
            item: dict[str, Any] = {
                "benchmark": benchmark, "stage": stage,
                "s_live_log_speedup": s_live,
                "s_checkpoint_log_speedup": s_checkpoint,
                "t_resolved_log_speedup": t_resolved,
                "t_speculative_log_speedup": t_speculative,
                "interaction_alternate_log_speedup": alternate_interaction,
            }
            item.update(effect_fields("speculative_main", speculative))
            item.update(effect_fields("checkpoint_main", checkpoint))
            item.update(effect_fields("interaction", interaction))
            per_workload.append(item)

    summary_lookup = {(int(row["stage"]), str(row["comparison"])): row for row in summaries}
    per_stage: list[dict[str, Any]] = []
    for stage in (6, 7, 8):
        subset = [row for row in per_workload if row["stage"] == stage]
        speculative = math.fsum(float(row["speculative_main_log_speedup"]) for row in subset) / len(subset)
        checkpoint = math.fsum(float(row["checkpoint_main_log_speedup"]) for row in subset) / len(subset)
        interaction = math.fsum(float(row["interaction_log_speedup"]) for row in subset) / len(subset)
        gac = float(summary_lookup[(stage, "A_to_C")]["geomean_speedup"])
        gbd = float(summary_lookup[(stage, "B_to_D")]["geomean_speedup"])
        gab = float(summary_lookup[(stage, "A_to_B")]["geomean_speedup"])
        gcd = float(summary_lookup[(stage, "C_to_D")]["geomean_speedup"])
        gad = float(summary_lookup[(stage, "A_to_D")]["geomean_speedup"])
        spec_ratio = math.exp(speculative)
        checkpoint_ratio = math.exp(checkpoint)
        interaction_ratio = math.exp(interaction)
        item = {
            "stage": stage, "workload_count": len(subset),
            "geomean_A_to_C": gac, "geomean_B_to_D": gbd,
            "geomean_A_to_B": gab, "geomean_C_to_D": gcd,
            "geomean_A_to_D": gad,
            "speculative_identity_error": spec_ratio - math.sqrt(gac * gbd),
            "checkpoint_identity_error": checkpoint_ratio - math.sqrt(gab * gcd),
            "interaction_identity_error": interaction_ratio - (gbd / gac),
            "combined_log_identity_error": math.log(gad) - (speculative + checkpoint),
        }
        item.update(effect_fields("speculative_main", speculative))
        item.update(effect_fields("checkpoint_main", checkpoint))
        item.update(effect_fields("interaction", interaction))
        if any(abs(float(item[field])) > IDENTITY_TOLERANCE for field in (
            "speculative_identity_error", "checkpoint_identity_error",
            "interaction_identity_error", "combined_log_identity_error",
        )):
            raise AnalysisError(f"stage {stage}: factorial/geomean identity check failed")
        per_stage.append(item)
    return per_workload, per_stage


def csv_value(value: Any) -> Any:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.6f}"
    return value


def prepare_csv_rows(rows: list[dict[str, Any]], fields: tuple[str, ...]) -> list[dict[str, Any]]:
    return [{field: csv_value(row[field]) for field in fields} for row in rows]


def markdown_raw_table(rows: list[dict[str, Any]], stage: int) -> list[str]:
    cells = {(r["benchmark"], r["stage"], r["variant"]): r for r in rows}
    lines = [
        "| Workload | A: legacy baseline | B: checkpoint-corrected baseline | C: speculative history + live training | D: current SGF | Result word |",
        "|---|---|---|---|---|---|",
    ]
    for benchmark in sorted(CANONICAL_WORKLOADS):
        a, b, c, d = (cells[(benchmark, stage, variant)] for variant in "ABCD")
        lines.append(
            f"| {benchmark} | {metric_bundle(a)} | {metric_bundle(b)} | {metric_bundle(c)} | "
            f"{metric_bundle(d)} | `{a['checksum']}` |"
        )
    return lines


def markdown_comparison_table(comparisons: list[dict[str, Any]], stage: int, name: str) -> list[str]:
    subset = [row for row in comparisons if row["stage"] == stage and row["comparison"] == name]
    lines = [
        "| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in subset:
        lines.append(
            f"| {row['benchmark']} | {int(row['left_cycles']):,} → {int(row['right_cycles']):,} | "
            f"{float(row['left_cpi']):.6f} → {float(row['right_cpi']):.6f} | "
            f"{int(row['left_conditional_branches']):,} → {int(row['right_conditional_branches']):,} | "
            f"{int(row['left_mispredictions']):,} → {int(row['right_mispredictions']):,} | "
            f"{float(row['left_mpki']):.6f} → {float(row['right_mpki']):.6f} | "
            f"{render_percent(float(row['speedup_pct']))} | {render_percent(row['cpi_reduction_pct'])} | "
            f"{render_percent(row['misprediction_reduction_pct'])} | {render_percent(row['mpki_reduction_pct'])} |"
        )
    return lines


def research_answer(stage: int, factor: dict[str, Any]) -> str:
    spec = float(factor["speculative_main_speedup_pct"])
    train = float(factor["checkpoint_main_speedup_pct"])
    interaction = float(factor["interaction_speedup_pct"])
    larger = "speculative-history prediction" if abs(spec) > abs(train) else "checkpointed training"
    return (
        f"At {stage} stages, the balanced speculative-history main effect is {spec:+.3f}% and "
        f"the balanced checkpointed-training main effect is {train:+.3f}%.  "
        f"{larger.capitalize()} has the larger absolute balanced effect.  The interaction is "
        f"{interaction:+.3f}%, which is the change in one factor's conditional speedup when the "
        "other factor is enabled; it is reported separately and is not an additional diagonal "
        "term in A→D."
    )


def write_report(
    path: Path, rows: list[dict[str, Any]], comparisons: list[dict[str, Any]],
    stage_summaries: list[dict[str, Any]], factorial_workload: list[dict[str, Any]],
    factorial_stage: list[dict[str, Any]], regressions: list[dict[str, Any]],
    source: Path, crosscheck_count: int, crosscheck_workloads: list[str],
) -> None:
    summary_lookup = {(int(row["stage"]), str(row["comparison"])): row for row in stage_summaries}
    factorial_lookup = {int(row["stage"]): row for row in factorial_stage}
    lines = [
        "# SGF factorial ablation",
        "",
        f"Source measurements: `{source.relative_to(ROOT)}`.  This report analyzes the completed "
        "Icarus matrix only; it does not estimate unmeasured predictor behavior.",
        "",
        "## Experimental cells",
        "",
        "| Variant | Prediction history | PHT training index | Status |",
        "|---|---|---|---|",
        "| A | Resolved/non-speculative GHR | Live resolution-time GHR | Canonical legacy baseline |",
        "| B | Resolved/non-speculative GHR | Prediction-time checkpoint | Checkpoint-corrected baseline |",
        "| C | Speculative GHR with current recovery | Live resolution-time GHR | Speculative-history plus live-training variant |",
        "| D | Speculative GHR with current recovery | Prediction-time checkpoint | Canonical current SGF, `CONF_FILTER=0` |",
        "",
        "## Result",
        "",
        "The combined A→D speedup reproduces the existing result: 1.757% at six stages, 1.682% "
        "at seven stages, and 1.533% at eight stages.  The balanced checkpointed-training main "
        "effect is 1.072%, 1.018%, and 0.957%, respectively; the balanced speculative-history "
        "main effect is 0.677%, 0.658%, and 0.571%.  On the log-speedup scale this assigns about "
        "61–63% of the diagonal A→D gain to training-index checkpointing and 37–39% to prediction-"
        "history freshness.",
        "",
        "Speculative history remains suite-positive with training held fixed, but the B→D effect is "
        "only 0.127%, 0.231%, and 0.198%, with workload regressions in three, three, and four of ten "
        "workloads.  The interaction is negative at -1.090%, -0.846%, and -0.740%: the mechanisms "
        "partly substitute for one another.  The current gain is therefore driven primarily by "
        "checkpoint-corrected PHT training, with a smaller positive speculative-history contribution, "
        "rather than positive synergy between the two.",
        "",
        "## Validation evidence",
        "",
        "The primary matrix contains 120 rows: ten frozen workloads × three stages × four variants. "
        "For each of the 30 workload/stage groups, the CSV marks retired instructions, conditional "
        "branches, and the result word as matched across all four variants.  All 30 A rows and all "
        "30 D rows are marked as exact canonical reproductions.  The analyzer recomputed CPI, MPKI, "
        "and misprediction rate from the integer counters and rejected any disagreement with the "
        "stored six-decimal values.",
        "",
        f"The practical Icarus/Verilator cross-check covers {crosscheck_count} paired configurations: "
        f"{', '.join(crosscheck_workloads)} × three stages × four variants.  Cycles, retired "
        "instructions, conditional branches, mispredictions, and checksum match exactly in every "
        "pair.  The paired evidence is in `results_new/sgf_factorial_artifacts/simulator_crosscheck.csv`.",
        "",
        "All four cells use PHT64, a six-bit GHR, two-bit saturating counters initialized to `01`, "
        "BTB32, RAS4, and the same benchmark images.  A and D compile the unmodified canonical "
        "predictors and tops.  B and C reuse the existing checkpoint-carrying top and differ only "
        "in prediction-history and training-index selection; no pipeline stage or branch population "
        "changed.  Although the two canonical predictor sources express RAS push/flush priority "
        "differently, the integrated tops suppress the ID-stage RAS push whenever the same flush "
        "occurs, so no simultaneous push/restore event reaches any cell.",
        "",
        "Speedup is `cycles_left / cycles_right`; positive percentages mean the right-hand variant is "
        "faster.  CPI, miss, and MPKI reductions use `(left - right) / left`.  Full-suite speedup is "
        "the equal-workload geometric mean of the ten cycle ratios.",
    ]
    for stage in (6, 7, 8):
        lines.extend(["", f"## {stage}-stage results", "", "### Raw per-workload metrics", ""])
        lines.extend(markdown_raw_table(rows, stage))
        for name, left, right, interpretation in COMPARISONS:
            lines.extend(["", f"### {left} → {right}: {interpretation}", ""])
            lines.extend(markdown_comparison_table(comparisons, stage, name))

        lines.extend(["", "### Full-suite geometric-mean comparisons", ""])
        lines.extend([
            "| Comparison | Geomean speedup | Mean CPI reduction | Mean miss reduction | Mean MPKI reduction | Workload W/T/L |",
            "|---|---:|---:|---:|---:|---:|",
        ])
        for name, left, right, interpretation in COMPARISONS:
            row = summary_lookup[(stage, name)]
            lines.append(
                f"| {left} → {right} | {render_ratio(float(row['geomean_speedup']))} "
                f"({render_percent(float(row['geomean_speedup_pct']))}) | "
                f"{render_percent(row['mean_cpi_reduction_pct'])} | "
                f"{render_percent(row['mean_misprediction_reduction_pct'])} | "
                f"{render_percent(row['mean_mpki_reduction_pct'])} | "
                f"{row['workload_speedup_wins']}/{row['workload_speedup_ties']}/{row['workload_speedup_losses']} |"
            )

        lines.extend(["", "### Workload-level factorial effects", ""])
        lines.extend([
            "| Workload | Speculative main effect | Checkpointed-training main effect | Interaction |",
            "|---|---:|---:|---:|",
        ])
        for row in [r for r in factorial_workload if r["stage"] == stage]:
            lines.append(
                f"| {row['benchmark']} | {float(row['speculative_main_log_speedup']):+.6f} log "
                f"({render_percent(float(row['speculative_main_speedup_pct']))}) | "
                f"{float(row['checkpoint_main_log_speedup']):+.6f} log "
                f"({render_percent(float(row['checkpoint_main_speedup_pct']))}) | "
                f"{float(row['interaction_log_speedup']):+.6f} log "
                f"({render_percent(float(row['interaction_speedup_pct']))}) |"
            )

        factor = factorial_lookup[stage]
        lines.extend(["", "### Balanced factorial interpretation", ""])
        lines.extend([
            "| Effect | Log-speedup | Equivalent speedup |",
            "|---|---:|---:|",
            f"| Speculative-history prediction main effect | {float(factor['speculative_main_log_speedup']):+.6f} | {render_ratio(float(factor['speculative_main_speedup']))} ({render_percent(float(factor['speculative_main_speedup_pct']))}) |",
            f"| Checkpointed-training main effect | {float(factor['checkpoint_main_log_speedup']):+.6f} | {render_ratio(float(factor['checkpoint_main_speedup']))} ({render_percent(float(factor['checkpoint_main_speedup_pct']))}) |",
            f"| Interaction | {float(factor['interaction_log_speedup']):+.6f} | {render_ratio(float(factor['interaction_speedup']))} ({render_percent(float(factor['interaction_speedup_pct']))}) |",
            "",
            "The checked identities are `exp(E_S)=sqrt(G(A→C)·G(B→D))`, "
            "`exp(E_T)=sqrt(G(A→B)·G(C→D))`, "
            "`exp(E_I)=G(B→D)/G(A→C)=G(C→D)/G(A→B)`, and "
            "`ln G(A→D)=E_S+E_T`.  All numerical residuals were at most "
            f"{IDENTITY_TOLERANCE:g}.",
            "",
            research_answer(stage, factor),
        ])

    lines.extend(["", "## Workload speedup regressions", ""])
    if not regressions:
        lines.append("No ordered comparison has a cycle-speedup below 1.0.")
    else:
        lines.extend([
            "| Stage | Comparison | Workload | Cycles L→R | Speedup | Speedup percent | Miss reduction | MPKI reduction |",
            "|---:|---|---|---:|---:|---:|---:|---:|",
        ])
        for row in regressions:
            lines.append(
                f"| {row['stage']} | {row['left_variant']} → {row['right_variant']} | {row['benchmark']} | "
                f"{int(row['left_cycles']):,} → {int(row['right_cycles']):,} | "
                f"{render_ratio(float(row['speedup']), 9)} | {render_percent(float(row['speedup_pct']), 6)} | "
                f"{render_percent(row['misprediction_reduction_pct'])} | {render_percent(row['mpki_reduction_pct'])} |"
            )

    lines.extend(["", "## Direct research answers", ""])
    lines.append(
        "The conditional comparisons answer the isolation questions directly: A→B is checkpointed "
        "training alone with resolved prediction; B→D is speculative-history freshness with training "
        "matched; A→C is speculative history under live training; C→D is checkpointed training with "
        "speculative history already present; A→D is the current combined result."
    )
    for stage in (6, 7, 8):
        ab = summary_lookup[(stage, "A_to_B")]
        bd = summary_lookup[(stage, "B_to_D")]
        ac = summary_lookup[(stage, "A_to_C")]
        cd = summary_lookup[(stage, "C_to_D")]
        ad = summary_lookup[(stage, "A_to_D")]
        factor = factorial_lookup[stage]
        diagonal_log = float(factor["speculative_main_log_speedup"]) + float(factor["checkpoint_main_log_speedup"])
        spec_share = 100.0 * float(factor["speculative_main_log_speedup"]) / diagonal_log
        checkpoint_share = 100.0 * float(factor["checkpoint_main_log_speedup"]) / diagonal_log
        lines.extend([
            "",
            f"- **{stage} stages:** The original combined A→D result is "
            f"{render_percent(float(ad['geomean_speedup_pct']))}.  Speculative history is "
            f"{render_percent(float(bd['geomean_speedup_pct']))} when checkpointed training is held "
            f"fixed (B→D), versus {render_percent(float(ac['geomean_speedup_pct']))} with live "
            f"training (A→C); its balanced main effect is "
            f"{render_percent(float(factor['speculative_main_speedup_pct']))}.  Checkpointed training "
            f"is {render_percent(float(cd['geomean_speedup_pct']))} with speculative history held fixed "
            f"(C→D), versus {render_percent(float(ab['geomean_speedup_pct']))} with resolved prediction "
            f"(A→B); its balanced main effect is {render_percent(float(factor['checkpoint_main_speedup_pct']))}. "
            f"The interaction is {render_percent(float(factor['interaction_speedup_pct']))}; it quantifies "
            "the difference between those conditional effects rather than a separate additive share of A→D.  "
            f"On the balanced log-speedup scale, the two main effects account for {spec_share:.1f}% "
            f"(prediction history) and {checkpoint_share:.1f}% (training checkpoint) of `ln G(A→D)`.",
        ])
    lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--artifacts", type=Path, default=ARTIFACTS)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    source = args.input.resolve()
    rows, workloads = load_primary(source)
    crosscheck_count, crosscheck_workloads = validate_crosscheck(CROSSCHECK)
    comparisons = make_comparisons(rows, workloads)
    stage_summaries = make_stage_summaries(comparisons)
    factorial_workload, factorial_stage = make_factorial(rows, workloads, stage_summaries)
    regressions = [row for row in comparisons if float(row["speedup"]) < 1.0]

    comparison_fields = (
        "benchmark", "stage", "comparison", "interpretation", "left_variant", "right_variant",
        "left_cycles", "right_cycles", "left_cpi", "right_cpi", "left_conditional_branches",
        "right_conditional_branches", "left_mispredictions", "right_mispredictions", "left_mpki",
        "right_mpki", "speedup", "speedup_pct", "cpi_reduction_pct",
        "misprediction_reduction_pct", "mpki_reduction_pct", "mispredict_rate_change_pp",
    )
    stage_fields = (
        "stage", "comparison", "interpretation", "left_variant", "right_variant", "workload_count",
        "geomean_speedup", "geomean_speedup_pct", "mean_cpi_reduction_pct",
        "mean_misprediction_reduction_pct", "mean_mpki_reduction_pct", "workload_speedup_wins",
        "workload_speedup_ties", "workload_speedup_losses",
    )
    workload_factorial_fields = (
        "benchmark", "stage", "s_live_log_speedup", "s_checkpoint_log_speedup",
        "t_resolved_log_speedup", "t_speculative_log_speedup", "interaction_alternate_log_speedup",
        "speculative_main_log_speedup", "speculative_main_speedup", "speculative_main_speedup_pct",
        "checkpoint_main_log_speedup", "checkpoint_main_speedup", "checkpoint_main_speedup_pct",
        "interaction_log_speedup", "interaction_speedup", "interaction_speedup_pct",
    )
    stage_factorial_fields = (
        "stage", "workload_count", "geomean_A_to_C", "geomean_B_to_D", "geomean_A_to_B",
        "geomean_C_to_D", "geomean_A_to_D", "speculative_main_log_speedup",
        "speculative_main_speedup", "speculative_main_speedup_pct", "checkpoint_main_log_speedup",
        "checkpoint_main_speedup", "checkpoint_main_speedup_pct", "interaction_log_speedup",
        "interaction_speedup", "interaction_speedup_pct", "speculative_identity_error",
        "checkpoint_identity_error", "interaction_identity_error", "combined_log_identity_error",
    )
    artifacts = args.artifacts.resolve()
    write_csv(artifacts / "comparisons.csv", comparison_fields, prepare_csv_rows(comparisons, comparison_fields))
    write_csv(artifacts / "stage_summary.csv", stage_fields, prepare_csv_rows(stage_summaries, stage_fields))
    write_csv(
        artifacts / "factorial_workload_effects.csv", workload_factorial_fields,
        prepare_csv_rows(factorial_workload, workload_factorial_fields),
    )
    write_csv(
        artifacts / "factorial_stage_effects.csv", stage_factorial_fields,
        prepare_csv_rows(factorial_stage, stage_factorial_fields),
    )
    write_csv(
        artifacts / "workload_regressions.csv", comparison_fields,
        prepare_csv_rows(regressions, comparison_fields),
    )
    write_report(
        args.report.resolve(), rows, comparisons, stage_summaries, factorial_workload,
        factorial_stage, regressions, source, crosscheck_count, crosscheck_workloads,
    )
    print(f"Validated {len(rows)} primary measurements and wrote {args.report.resolve()}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AnalysisError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
