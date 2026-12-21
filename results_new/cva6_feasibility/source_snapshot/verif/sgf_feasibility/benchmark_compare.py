#!/usr/bin/env python3
"""Check exact B/C architectural equivalence and report pilot metrics."""

from __future__ import annotations

import argparse
import filecmp
import re
from decimal import Decimal
from pathlib import Path


RESULT = re.compile(
    r"^PERF_RESULT workload=(\S+) variant=(\S+) cycles=(\d+) "
    r"instructions=(\d+) branches=(\d+) mispredictions=(\d+) "
    r"signature=([0-9a-fA-F]+)$"
)


def parse_result(path: Path) -> dict[str, object]:
    matches = []
    for line in path.read_text(errors="replace").splitlines():
        match = RESULT.match(line)
        if match:
            matches.append(match.groups())
    if len(matches) != 1:
        raise SystemExit(f"{path}: expected one PERF_RESULT, found {len(matches)}")
    workload, variant, cycles, instructions, branches, misses, signature = matches[0]
    result: dict[str, object] = {
        "workload": workload,
        "variant": variant,
        "cycles": int(cycles),
        "instructions": int(instructions),
        "branches": int(branches),
        "mispredictions": int(misses),
        "signature": signature.lower(),
    }
    if result["instructions"] == 0:
        raise SystemExit(f"{path}: zero measured instructions")
    result["mpki"] = Decimal(1000) * Decimal(result["mispredictions"]) / Decimal(result["instructions"])
    result["cpi"] = Decimal(result["cycles"]) / Decimal(result["instructions"])
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline_log", type=Path)
    parser.add_argument("candidate_log", type=Path)
    parser.add_argument("baseline_trace", type=Path)
    parser.add_argument("candidate_trace", type=Path)
    args = parser.parse_args()

    baseline = parse_result(args.baseline_log)
    candidate = parse_result(args.candidate_log)
    if baseline["workload"] != candidate["workload"]:
        raise SystemExit("workload names differ")
    if baseline["variant"] != "baseline" or candidate["variant"] != "candidate":
        raise SystemExit("logs are not an ordered baseline/candidate pair")
    for key in ("instructions", "branches", "signature"):
        if baseline[key] != candidate[key]:
            raise SystemExit(
                f"ARCHITECTURAL MISMATCH: {key}: "
                f"B={baseline[key]} C={candidate[key]}"
            )
    if not filecmp.cmp(args.baseline_trace, args.candidate_trace, shallow=False):
        raise SystemExit("ARCHITECTURAL MISMATCH: exact ordered RVFI traces differ")

    speedup = Decimal(baseline["cycles"]) / Decimal(candidate["cycles"])
    print(
        "ARCHITECTURAL_MATCH "
        f"workload={baseline['workload']} instructions={baseline['instructions']} "
        f"branches={baseline['branches']} signature={baseline['signature']} trace=exact"
    )
    for result in (baseline, candidate):
        print(
            "METRIC "
            f"workload={result['workload']} variant={result['variant']} "
            f"cycles={result['cycles']} instructions={result['instructions']} "
            f"branches={result['branches']} mispredictions={result['mispredictions']} "
            f"mpki={result['mpki']:.6f} cpi={result['cpi']:.6f} "
            f"signature={result['signature']}"
        )
    print(f"SGF_SPEEDUP workload={baseline['workload']} ratio={speedup:.9f}")


if __name__ == "__main__":
    main()
