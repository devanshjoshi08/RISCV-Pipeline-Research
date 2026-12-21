#!/usr/bin/env python3
"""Run the fixed custom-core SGF 2x2 factorial ablation."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "results_new" / "sgf_factorial_artifacts"
WORK = HERE / "work"
LOGS = ARTIFACTS / "logs"
TB = ROOT / "tb" / "sgf_evaluation_tb.sv"
FACTOR_PREDICTOR = HERE / "branch_predictor_factorial.sv"
PRIMARY_CSV = ROOT / "results_new" / "sgf_factorial_ablation.csv"
CANONICAL_CSV = ROOT / "results_new" / "results.csv"
RESULT_RE = re.compile(
    r"^RESULT cycles=(\d+) instructions=(\d+) branches=(\d+) "
    r"mispredictions=(\d+) checksum=([0-9a-fA-F]{8})$", re.MULTILINE
)


class StudyError(RuntimeError):
    pass


@dataclass(frozen=True)
class Benchmark:
    name: str
    program: Path
    data: Path | None = None


@dataclass(frozen=True)
class Variant:
    stage: int
    label: str
    speculative_history: int
    checkpoint_training: int
    top: str
    sources: tuple[Path, ...]
    defines: tuple[str, ...] = ()

    @property
    def key(self) -> str:
        return f"{self.stage}_{self.label}"


SHARED = tuple(
    ROOT / "rtl" / name
    for name in (
        "pkg_riscv.sv", "alu.sv", "mdu.sv", "control.sv", "branch_unit.sv",
        "csr_unit.sv", "regfile.sv", "imm_gen.sv", "pc.sv", "icache.sv",
        "imem.sv", "dmem.sv", "pipe_if_id.sv", "pipe_id_ex.sv",
        "pipe_ex_mem.sv", "pipe_mem_wb.sv", "pipe_ex1_ex2.sv",
    )
)


def stage_sources(stage: int, sgf_top: bool) -> tuple[str, tuple[Path, ...]]:
    suffix = "_sgf" if sgf_top else ""
    if stage == 6:
        top = f"rv32i_pipeline{suffix}_top"
        extra = (
            ROOT / "rtl" / "forwarding_unit.sv",
            ROOT / "rtl" / "hazard_unit.sv",
            ROOT / "rtl" / f"{top}.sv",
        )
    elif stage == 7:
        top = f"rv32i_pipeline_7stage{suffix}_top"
        extra = (
            ROOT / "rtl_7stage" / "forwarding_unit.sv",
            ROOT / "rtl_7stage" / "hazard_unit.sv",
            ROOT / "rtl_7stage" / "pipe_if1_if2.sv",
            ROOT / "rtl_7stage" / f"{top}.sv",
        )
    elif stage == 8:
        top = f"rv32i_pipeline_8stage{suffix}_top"
        extra = (
            ROOT / "rtl_8stage" / "forwarding_unit.sv",
            ROOT / "rtl_8stage" / "hazard_unit.sv",
            ROOT / "rtl_8stage" / "pipe_if1_if2.sv",
            ROOT / "rtl_8stage" / "pipe_mem1_mem2.sv",
            ROOT / "rtl_8stage" / f"{top}.sv",
        )
    else:
        raise ValueError(stage)
    return top, extra


def make_variant(stage: int, label: str) -> Variant:
    if label == "A":
        top, extra = stage_sources(stage, False)
        predictor = ROOT / "rtl" / "branch_predictor.sv"
        return Variant(stage, label, 0, 0, top, SHARED + (predictor,) + extra)
    if label == "D":
        top, extra = stage_sources(stage, True)
        predictor = ROOT / "rtl" / "branch_predictor_sgf.sv"
        return Variant(
            stage, label, 1, 1, top, SHARED + (predictor,) + extra,
            ("SGF_CONF_FILTER=0",),
        )
    if label in ("B", "C"):
        top, extra = stage_sources(stage, True)
        spec = int(label == "C")
        checkpoint = int(label == "B")
        return Variant(
            stage, label, spec, checkpoint, top,
            SHARED + (FACTOR_PREDICTOR,) + extra,
            (
                f"FACTOR_SPECULATIVE_HISTORY={spec}",
                f"FACTOR_CHECKPOINT_TRAINING={checkpoint}",
            ),
        )
    raise ValueError(label)


def benchmarks() -> list[Benchmark]:
    asm = ROOT / "programs" / "asm"
    return [
        Benchmark("bench_branch_heavy", asm / "bench_branch_heavy.hex"),
        Benchmark("coremark", asm / "coremark_official.hex", ROOT / "programs/coremark/data.hex"),
        Benchmark("aha-mont64", asm / "embench_aha-mont64.hex", asm / "embench_aha-mont64_data.hex"),
        Benchmark("crc32", asm / "embench_crc32.hex", asm / "embench_crc32_data.hex"),
        Benchmark("edn", asm / "embench_edn.hex", asm / "embench_edn_data.hex"),
        Benchmark("huffbench", asm / "embench_huffbench.hex", asm / "embench_huffbench_data.hex"),
        Benchmark("sglib-combined", asm / "embench_sglib-combined.hex", asm / "embench_sglib-combined_data.hex"),
        Benchmark("statemate", asm / "embench_statemate.hex", asm / "embench_statemate_data.hex"),
        Benchmark("matmult-int", ROOT / "programs/embench/matmult-int.hex"),
        Benchmark("nettle-aes", ROOT / "programs/embench/nettle-aes.hex", ROOT / "programs/embench/nettle-aes_data.hex"),
    ]


def run_checked(command: list[str], cwd: Path, timeout: int | None = None) -> str:
    try:
        result = subprocess.run(
            command, cwd=cwd, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise StudyError(f"timeout: {' '.join(command[:2])}") from error
    if result.returncode:
        raise StudyError(f"command failed ({result.returncode}): {' '.join(command)}\n{result.stdout}")
    return result.stdout


def compile_variant(item: Variant, backend: str) -> Path:
    build = WORK / "build" / backend / item.key
    build.mkdir(parents=True, exist_ok=True)
    define_args = [f"-D{value}" for value in item.defines]
    if backend == "icarus":
        executable = build / f"sim_{item.key}.vvp"
        command = [
            "iverilog", "-g2012", "-Wall", "-s", "sgf_evaluation_tb",
            f"-DDUT_MODULE={item.top}", *define_args, "-o", str(executable),
            *(str(path) for path in item.sources), str(TB),
        ]
    elif backend == "verilator":
        executable = build / f"sim_{item.key}"
        command = [
            "verilator", "--binary", "--timing", "--assert", "-Wno-fatal",
            "-j", "0", "--top-module", "sgf_evaluation_tb",
            f"-DDUT_MODULE={item.top}", *define_args,
            "--Mdir", str(build), "-o", executable.name,
            *(str(path) for path in item.sources), str(TB),
        ]
    else:
        raise ValueError(backend)
    output = run_checked(command, ROOT)
    (LOGS / f"compile_{backend}_{item.key}.log").write_text(output)
    return executable


def simulate(bench: Benchmark, item: Variant, executable: Path, backend: str,
             max_cycles: int, timeout: int) -> dict[str, object]:
    run_dir = WORK / "runs" / backend / bench.name / item.key
    run_dir.mkdir(parents=True, exist_ok=True)
    log = LOGS / f"{backend}_{bench.name}_{item.key}.log"
    # Runs are intentionally never resumed from an unkeyed text log.  This
    # keeps a changed source, image, define, simulator, or runner from being
    # mixed into a new matrix under an old RESULT line.
    shutil.copy2(bench.program, run_dir / "program.hex")
    command = ["vvp", str(executable)] if backend == "icarus" else [str(executable)]
    command.append(f"+MAX_CYCLES={max_cycles}")
    if bench.data is not None:
        command.append(f"+DATA_HEX={bench.data.resolve()}")
    output = run_checked(command, run_dir, timeout)
    log.write_text(output)
    match = RESULT_RE.search(output)
    if match is None:
        raise StudyError(f"missing RESULT: {backend} {bench.name} {item.key}")
    cycles, instructions, branches, misses = map(int, match.groups()[:4])
    checksum = int(match.group(5), 16)
    if cycles <= 0 or instructions <= 0 or branches <= 0:
        raise StudyError(f"invalid zero metric: {backend} {bench.name} {item.key}")
    return {
        "simulator": backend,
        "benchmark": bench.name,
        "stage": item.stage,
        "variant": item.label,
        "speculative_history": item.speculative_history,
        "checkpoint_training": item.checkpoint_training,
        "cycles": cycles,
        "retired_instructions": instructions,
        "conditional_branches": branches,
        "mispredictions": misses,
        "cpi": cycles / instructions,
        "mpki": 1000.0 * misses / instructions,
        "mispredict_rate_pct": 100.0 * misses / branches,
        "checksum": checksum,
    }


def load_canonical() -> dict[tuple[str, int, str], tuple[int, ...]]:
    output: dict[tuple[str, int, str], tuple[int, ...]] = {}
    with CANONICAL_CSV.open(newline="") as handle:
        for row in csv.DictReader(handle):
            label = "A" if row["design"] == "baseline" else "D"
            output[(row["benchmark"], int(row["stage"]), label)] = (
                int(row["cycles"]), int(row["instructions"]), int(row["branches"]),
                int(row["mispredictions"]), int(row["checksum"], 16),
            )
    return output


def validate(rows: list[dict[str, object]], selected: list[Benchmark]) -> None:
    expected_keys = {
        (backend, bench.name, stage, label)
        for backend in sorted({str(row["simulator"]) for row in rows})
        for bench in selected for stage in (6, 7, 8) for label in "ABCD"
    }
    found_keys = {
        (str(row["simulator"]), str(row["benchmark"]), int(row["stage"]), str(row["variant"]))
        for row in rows
    }
    if found_keys != expected_keys:
        raise StudyError(f"matrix key mismatch: missing={expected_keys-found_keys} extra={found_keys-expected_keys}")
    canonical = load_canonical()
    for backend in sorted({str(row["simulator"]) for row in rows}):
        for bench in selected:
            for stage in (6, 7, 8):
                group = [
                    row for row in rows
                    if row["simulator"] == backend and row["benchmark"] == bench.name
                    and row["stage"] == stage
                ]
                for field in ("retired_instructions", "conditional_branches", "checksum"):
                    values = {int(row[field]) for row in group}
                    if len(values) != 1:
                        raise StudyError(f"architectural mismatch {backend} {bench.name} stage {stage}: {field}={values}")
                for row in group:
                    if row["variant"] in ("A", "D"):
                        observed = (
                            int(row["cycles"]), int(row["retired_instructions"]),
                            int(row["conditional_branches"]), int(row["mispredictions"]),
                            int(row["checksum"]),
                        )
                        expected = canonical[(bench.name, stage, str(row["variant"]))]
                        if observed != expected:
                            raise StudyError(
                                f"canonical reproduction failed {backend} {bench.name} "
                                f"stage {stage} {row['variant']}: {observed} != {expected}"
                            )


FIELDS = (
    "benchmark", "stage", "variant", "speculative_history",
    "checkpoint_training", "backend", "cycles", "retired_instructions",
    "conditional_branches", "mispredictions", "cpi", "mpki",
    "mispredict_rate_pct", "checksum", "matched_retired_instructions",
    "matched_conditional_branches", "matched_checksum", "canonical_reproduction",
)


def render_row(row: dict[str, object]) -> dict[str, object]:
    output = {key: row[key] for key in FIELDS if key in row}
    output["backend"] = row["simulator"]
    for key in ("cpi", "mpki", "mispredict_rate_pct"):
        output[key] = f"{float(row[key]):.6f}"
    output["checksum"] = f"0x{int(row['checksum']):08x}"
    output["matched_retired_instructions"] = "yes"
    output["matched_conditional_branches"] = "yes"
    output["matched_checksum"] = "yes"
    output["canonical_reproduction"] = "yes" if row["variant"] in ("A", "D") else "n/a"
    return output


def write_primary(rows: list[dict[str, object]]) -> None:
    rendered = [render_row(row) for row in rows if row["simulator"] == "icarus"]
    rendered.sort(key=lambda row: (str(row["benchmark"]), int(row["stage"]), str(row["variant"])))
    if len(rendered) != 120:
        raise StudyError(f"primary matrix must have 120 rows, got {len(rendered)}")
    temporary = PRIMARY_CSV.with_suffix(".csv.tmp")
    with temporary.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rendered)
    os.replace(temporary, PRIMARY_CSV)


def write_crosscheck(rows: list[dict[str, object]]) -> None:
    grouped: dict[tuple[str, int, str], dict[str, dict[str, object]]] = {}
    for row in rows:
        key = (str(row["benchmark"]), int(row["stage"]), str(row["variant"]))
        grouped.setdefault(key, {})[str(row["simulator"])] = row
    for key, pair in grouped.items():
        if set(pair) != {"icarus", "verilator"}:
            raise StudyError(f"incomplete simulator pair {key}: {set(pair)}")
        for field in ("cycles", "retired_instructions", "conditional_branches", "mispredictions", "checksum"):
            if pair["icarus"][field] != pair["verilator"][field]:
                raise StudyError(f"simulator mismatch {key} {field}")
    path = ARTIFACTS / "simulator_crosscheck.csv"
    fields = ("simulator",) + FIELDS
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in sorted(rows, key=lambda r: (
            str(r["benchmark"]), int(r["stage"]), str(r["variant"]), str(r["simulator"])
        )):
            rendered = render_row(row)
            writer.writerow({"simulator": row["simulator"], **rendered})


def crosscheck_verilator_against_primary(rows: list[dict[str, object]]) -> None:
    """Pair a Verilator subset with the already validated Icarus primary rows."""
    with PRIMARY_CSV.open(newline="") as handle:
        primary = {
            (row["benchmark"], int(row["stage"]), row["variant"]): row
            for row in csv.DictReader(handle)
        }
    fields = (
        "benchmark", "stage", "variant", "icarus_cycles", "verilator_cycles",
        "icarus_retired_instructions", "verilator_retired_instructions",
        "icarus_conditional_branches", "verilator_conditional_branches",
        "icarus_mispredictions", "verilator_mispredictions",
        "icarus_checksum", "verilator_checksum", "all_five_fields_match",
    )
    output: list[dict[str, object]] = []
    for row in sorted(rows, key=lambda r: (
        str(r["benchmark"]), int(r["stage"]), str(r["variant"])
    )):
        key = (str(row["benchmark"]), int(row["stage"]), str(row["variant"]))
        if key not in primary:
            raise StudyError(f"Verilator cross-check key absent from Icarus primary: {key}")
        reference = primary[key]
        observed = {
            "cycles": int(row["cycles"]),
            "retired_instructions": int(row["retired_instructions"]),
            "conditional_branches": int(row["conditional_branches"]),
            "mispredictions": int(row["mispredictions"]),
            "checksum": f"0x{int(row['checksum']):08x}",
        }
        expected = {
            "cycles": int(reference["cycles"]),
            "retired_instructions": int(reference["retired_instructions"]),
            "conditional_branches": int(reference["conditional_branches"]),
            "mispredictions": int(reference["mispredictions"]),
            "checksum": reference["checksum"],
        }
        if observed != expected:
            raise StudyError(f"Icarus/Verilator mismatch {key}: {observed} != {expected}")
        output.append({
            "benchmark": key[0], "stage": key[1], "variant": key[2],
            "icarus_cycles": expected["cycles"], "verilator_cycles": observed["cycles"],
            "icarus_retired_instructions": expected["retired_instructions"],
            "verilator_retired_instructions": observed["retired_instructions"],
            "icarus_conditional_branches": expected["conditional_branches"],
            "verilator_conditional_branches": observed["conditional_branches"],
            "icarus_mispredictions": expected["mispredictions"],
            "verilator_mispredictions": observed["mispredictions"],
            "icarus_checksum": expected["checksum"], "verilator_checksum": observed["checksum"],
            "all_five_fields_match": "yes",
        })
    path = ARTIFACTS / "simulator_crosscheck.csv"
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(f"crosscheck={path} paired_configurations={len(output)}")


def protected_hashes(selected: list[Benchmark], variants: list[Variant]) -> dict[str, str]:
    paths = {path for item in variants for path in item.sources}
    paths |= {TB, CANONICAL_CSV, Path(__file__)}
    paths |= {
        path for bench in selected for path in (bench.program, bench.data)
        if path is not None
    }
    return {str(path.relative_to(ROOT)): sha256(path) for path in sorted(paths)}


def write_preservation(before: dict[str, str], after: dict[str, str]) -> None:
    changed = sorted(path for path in before if before[path] != after.get(path))
    added_or_missing = sorted(set(before) ^ set(after))
    payload = {
        "status": "pass" if not changed and not added_or_missing else "fail",
        "files_checked": len(before),
        "changed": changed,
        "added_or_missing": added_or_missing,
        "before": before,
        "after": after,
    }
    (ARTIFACTS / "preservation_check.json").write_text(json.dumps(payload, indent=2) + "\n")
    if payload["status"] != "pass":
        raise StudyError(f"protected study inputs changed during the run: {changed + added_or_missing}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_manifest(selected: list[Benchmark], variants: list[Variant], backends: tuple[str, ...]) -> None:
    source_paths = sorted({path for item in variants for path in item.sources} | {TB, Path(__file__)})
    image_paths = sorted({path for bench in selected for path in (bench.program, bench.data) if path is not None})
    manifest = {
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "backends": list(backends),
        "tools": {
            "iverilog": subprocess.check_output(["iverilog", "-V"], text=True, stderr=subprocess.STDOUT).splitlines()[0],
            "verilator": subprocess.check_output(["verilator", "--version"], text=True).strip(),
        },
        "sources": {str(path.relative_to(ROOT)): sha256(path) for path in source_paths},
        "images": {str(path.relative_to(ROOT)): sha256(path) for path in image_paths},
        "variants": {
            item.key: {
                "label": item.label,
                "speculative_history": item.speculative_history,
                "checkpoint_training": item.checkpoint_training,
                "top": item.top,
                "defines": list(item.defines),
            }
            for item in variants
        },
    }
    (ARTIFACTS / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=("icarus", "verilator", "both"), default="icarus")
    parser.add_argument("--benchmarks", nargs="+", metavar="NAME")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--max-cycles", type=int, default=50_000_000)
    parser.add_argument("--timeout", type=int, default=900)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    backends = ("icarus", "verilator") if args.backend == "both" else (args.backend,)
    if "icarus" in backends and (shutil.which("iverilog") is None or shutil.which("vvp") is None):
        raise StudyError("Icarus tools are unavailable")
    if "verilator" in backends and shutil.which("verilator") is None:
        raise StudyError("Verilator is unavailable")
    selected = benchmarks()
    if args.benchmarks:
        names = set(args.benchmarks)
        selected = [bench for bench in selected if bench.name in names]
        if names != {bench.name for bench in selected}:
            raise StudyError(f"unknown workloads: {sorted(names-{bench.name for bench in selected})}")
    for bench in selected:
        for path in (bench.program, bench.data):
            if path is not None and not path.is_file():
                raise StudyError(f"missing frozen image {path}")
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    variants = [make_variant(stage, label) for stage in (6, 7, 8) for label in "ABCD"]
    hashes_before = protected_hashes(selected, variants)
    write_manifest(selected, variants, backends)
    executables: dict[tuple[str, str], Path] = {}
    for backend in backends:
        for item in variants:
            print(f"compile {backend} {item.key}", flush=True)
            executables[(backend, item.key)] = compile_variant(item, backend)
    tasks = [
        (backend, bench, item) for backend in backends
        for bench in selected for item in variants
    ]
    rows: list[dict[str, object]] = []
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as executor:
        futures = {
            executor.submit(
                simulate, bench, item, executables[(backend, item.key)], backend,
                args.max_cycles, args.timeout,
            ): (backend, bench, item)
            for backend, bench, item in tasks
        }
        for index, future in enumerate(as_completed(futures), 1):
            backend, bench, item = futures[future]
            rows.append(future.result())
            print(f"[{index}/{len(tasks)}] {backend} {bench.name} {item.key}", flush=True)
    validate(rows, selected)
    if "icarus" in backends and len(selected) == 10:
        write_primary(rows)
        print(f"primary={PRIMARY_CSV}")
    if len(backends) == 2:
        write_crosscheck(rows)
        print(f"crosscheck={ARTIFACTS/'simulator_crosscheck.csv'}")
    elif backends == ("verilator",) and PRIMARY_CSV.is_file():
        crosscheck_verilator_against_primary(rows)
    write_preservation(hashes_before, protected_hashes(selected, variants))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except StudyError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
