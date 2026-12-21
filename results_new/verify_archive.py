"""Check published logs, source snapshots and tables without changing them."""
import csv
import hashlib
import itertools
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def data(name):
    return json.loads((HERE / name).read_text())


def hashes(files, base=ROOT):
    for name, expected in files.items():
        if isinstance(expected, dict):
            expected = expected["sha256"]
        assert hashlib.sha256((base / name).read_bytes()).hexdigest() == expected, name


def check_sweep():
    folder = "parameter_sweep_study"
    manifest = data(folder + "/manifest.json")
    hashes(manifest["sources"])
    hashes(manifest["images"])
    designs = ("baseline", "sgf")
    settings = [config["key"] for config in manifest["configs"]]
    grid = set(itertools.product(settings, ("6", "7", "8"), designs, manifest["benchmark_names"]))
    results = rows("parameter_sweep.csv")
    assert len(grid) == len(results) == manifest["simulation_count"] == 900
    for row in results:
        fields = tuple(row[k] for k in ("key", "stage", "design", "benchmark"))
        grid.remove(fields)
        log = HERE / folder / "logs" / ("_".join(fields) + ".log")
        match = re.search(r"RESULT cycles=(\d+) instructions=(\d+) branches=(\d+) "
                          r"mispredictions=(\d+) checksum=([0-9a-fA-F]+)", log.read_text())
        assert match, log
        for i, field in enumerate(("cycles", "instructions", "branches", "mispredictions"), 1):
            assert int(row[field]) == int(match[i]), (log, field)
        assert int(match[5], 16) == int(row["checksum"], 16), log
    assert not grid
    print("Verified 900 sweep rows against their logs and the recorded source and image hashes.")


def check_factorial():
    folder = "sgf_factorial_artifacts"
    manifest = data(folder + "/primary_input_manifest.json")
    for key in ("all_compiled_source_hashes", "all_benchmark_image_hashes"):
        hashes(manifest[key])
    hashes({"sgf_factorial_ablation.csv": manifest["primary_csv_sha256"],
            "sgf_factorial_ablation_report.md": manifest["report_sha256"]}, HERE)
    primary = rows("sgf_factorial_ablation.csv")
    paired = rows(folder + "/simulator_crosscheck.csv")
    assert len(primary) == manifest["primary_rows"] == 120
    assert len(paired) == manifest["crosscheck_paired_configurations"] == 48
    index = {(r["benchmark"], r["stage"], r["variant"]): r for r in primary}
    assert len(index) == len(primary)
    seen = set()
    for r in paired:
        key = r["benchmark"], r["stage"], r["variant"]
        assert key not in seen
        seen.add(key)
        for field in ("cycles", "retired_instructions", "conditional_branches", "mispredictions", "checksum"):
            assert r["icarus_" + field] == r["verilator_" + field] == index[key][field], (key, field)
    print("Verified the 120-row factorial archive and all 48 paired simulator comparisons.")


def check_cva6():
    snapshot = data("cva6_feasibility/source_manifest.json")
    monitor = data("cva6_characterization_artifacts/manifest.json")
    assert snapshot["base_commit"] == monitor["base_commit"]
    hashes(snapshot["files"], HERE / "cva6_feasibility/source_snapshot")
    hashes(monitor["artifacts"])
    results = rows("cva6_full_results.csv")
    assert len(results) == 20 and all(r["architectural_match"] == "yes" for r in results)
    print("Verified", len(snapshot["files"]), "CVA6 files,", len(monitor["artifacts"]),
          "characterization artifacts and 20 result flags.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python without optimization to enable checks.")
    check_sweep()
    check_factorial()
    check_cva6()
