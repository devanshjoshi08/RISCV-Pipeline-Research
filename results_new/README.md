# Pipeline and CVA6 experiments

This directory collects the earlier speculative global history forwarding (SGF) studies. The [combined research branch](https://github.com/devanshjoshi08/RISCV-Pipeline-Research/tree/research/tc-history-evaluation) also contains the later out-of-order processor studies and partner handoff. The [original paper sources](../paper/) predate these follow-ups.

## Start with the controls

The original SGF comparison changed both the branch history used to predict and the index used to train. Read the [factorial analysis](sgf_factorial_ablation_report.md) first to separate the two effects. The [CVA6 characterization](cva6_characterization_report.md) then compares a shared prediction table with independently trained tables. The [CVA6 feasibility report](cva6_feasibility_report.md) documents a separate limitation when an older fault cancels a younger branch.

| Question | Analysis | Reusable artifacts |
| --- | --- | --- |
| Do the simulation backends agree? | [Validation](validation_report.md) · [Summary](analysis_summary.md) | [Cross-check](simulator_crosscheck.csv) · [Icarus](results.csv) · [Verilator](results_verilator.csv) |
| How often do histories differ? | [Characterization](characterization_report.md) · [Simple selector](simple_selector_report.md) | [Totals](characterization_totals.csv) · [Selector table](simple_selector_analysis.csv) |
| How much comes from training versus prediction? | [Four-way comparison](sgf_factorial_ablation_report.md) | [120 runs](sgf_factorial_ablation.csv) · [48 cross-checks](sgf_factorial_artifacts/simulator_crosscheck.csv) · [Runner](sgf_factorial_study/) |
| How sensitive is the comparison to storage? | [Parameter sweep](parameter_sweep_report.md) | [900 runs](parameter_sweep.csv) · [Sources, logs and manifests](parameter_sweep_study/) |
| How do the follow-up variants compare? | [Paired comparisons](continuation_sgf_fix_study/comparisons.csv) | [Run table](continuation_sgf_fix_study/results.csv) · [Sources](continuation_sgf_fix_study/src/) |
| Where are the modeled limits? | [Storage controls](continuation_limit_study/equal_storage_best.csv) · [Thresholds](continuation_limit_study/thresholds.csv) | [Replay check](continuation_limit_study/validation_rtl_replay.csv) · [Model and tables](continuation_limit_study/) |
| How was the external core selected? | [Candidates](external_core_candidates.md) · [Integration plan](external_core_integration_plan.md) | [Source audits](external_core_research/) |
| What was changed in CVA6? | [Modification inventory](cva6_modified_files.md) · [Pilot](cva6_pilot_report.md) | [Snapshot](cva6_feasibility/source_snapshot/) · [Patch](cva6_feasibility/tracked_changes.patch) · [Pilot table](cva6_pilot_results.csv) |
| How did CVA6 behave? | [Report](cva6_characterization_report.md) | [Full runs](cva6_full_results.csv) · [Summary](cva6_characterization_summary.csv) · [Monitor](cva6_characterization_artifacts/) |
| What was measured on FPGA? | [Cost](hardware_cost_report.md) · [Timing](timing_closure_sweep/timing_report.md) | [Hardware outputs](vivado_hardware_run_2026-09-17/) · [Timing sweep](timing_closure_sweep/) |

## Verify the archived measurements

From the repository root, run `python3 -B results_new/verify_archive.py` with the Python standard library. It reads the 900 sweep logs, the factorial hashes and paired comparisons, and the CVA6 snapshot and characterization manifests. It leaves archived files unchanged. Matching architectural signatures cover only the observed workloads and checks.

Historical preservation audits compare the repository as it existed at the recorded study revision. Some original runners write to their source directories. Use a separate checkout for reruns. Old absolute paths in compiler logs, scripts and manifests identify the machines that produced the data. Large original event streams, temporary images, build caches and generated simulators stay outside the repository. The `local_qwen*.txt` files are historical advisory notes. Experimental conclusions should be checked against the tables and logs.

## Third-party material

The [CVA6 snapshot manifest](cva6_feasibility/source_manifest.json) records [the upstream revision](https://github.com/openhwgroup/cva6/tree/81245a47fad8fe1a5d562d953ef2662e099def76). The [upstream notices](cva6_feasibility/upstream_notices/) are stored beside the snapshot so its contents can be checked byte for byte. See the [benchmark provenance](cva6_feasibility/source_snapshot/verif/sgf_feasibility/benchmarks/PROVENANCE.md) and the repository [NOTICE](../NOTICE) for third-party benchmark sources.
