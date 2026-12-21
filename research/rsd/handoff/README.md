# Paused for partner review

20 December 2026. No simulations, builds for new experiments or autonomous study are pending. No new manuscript. This pause supersedes the next-step suggestions in older dashboards. Keep the research goal paused until explicit feedback.

- [One-page decision brief](../../../output/pdf/Research-Brief.pdf)
- [Detailed handoff with evidence links](../../../output/pdf/Research-Handoff.pdf)
- [Portable partner kit](../../../output/pdf/Research-Review-Kit.zip)

Extract the kit together. Open Evidence/index.html and use the E numbers at the foot of the report pages. Local links in a standalone PDF require the extracted Evidence folder. Ordinary Python 3 with lzma can run `python3 -B verify.py` in the extracted folder. The partner kit includes the 15 evidence groups and two self-contained log checks. It omits full simulator builds, applications and raw input traces. Source notes may refer to additional files in the full repository.

## Decision dashboard

| Topic | State at pause | Decision for review |
|---|---|---|
| Earlier cores | [Custom pipeline and CVA6](historical/) | Hold the training index fixed when isolating history freshness. Architectural signatures cannot certify precise speculative state. |
| Memory interaction | [GSM intervention](../tc/admission/memory/README.md) and [sort](../audit/E7.md) | Strongest causal motivation. One is a real load replay, the other a discarded pair. Generality with realistic training and aging remains unknown. |
| History encoding | [Capacity](../tc/theory/README.md), [matched loop](../tc/cross/README.md) and [retention](../tc/survival/README.md) | Keep the bounded representation result. Close the speed claim. |
| Timing and update identity | [Calendar](../chains/scheduler/README.md) and [PIP](../chains/modern/README.md) | Use corrected controls and preserve the original runs. No inference about other installations or contests. |
| Expensive errors | [Equal perfect answers](../chains/equal/README.md) and [live steering](../horizon/steering/README.md) | Motivation survives. Online answer supply and timing remain missing. |
| Recovery | [Completed byte test](../rejoin/fetch/README.md), [census](../rejoin/audit/README.md), [EDN](../rejoin/reuse/README.md) | Byte screen failed both pooled gates. The three-program recurrence count and single-program observer check do not resolve operand identity or useful consumer lead. |
| Next action | Human review only | Decide between causal characterization and a performance mechanism. Define what result would change that choice. All current workloads are exposed. |

Independent notes preserve the [infrastructure inventory](independent/infra.md), [skeptical review](independent/critique.md) and [reading review](independent/reading.md). The skeptical review gives the simulator audit greatest weight for certainty. The report prioritizes the memory result for research potential because it directly reverses cycle ranking. Two recent proceedings items are metadata-only leads.

## Evidence and verification record

The out-of-order freeze is `887f41b0eeac141b1262558f9eb568b5538a4f53` on research/tc-history-evaluation. A clean export passed `bash chains/check.sh`, `bash rejoin/check.sh`, `python3 -B tc/admission/memory/trigger/verify_trigger.py` and `python3 -B tc/admission/memory/single/check.py` from research/rsd. Original local artifacts allowed stronger checks against the EDN trace and the three application ROMs. The latter are optional dependencies outside the portable kit. The first failed observer capture remains in the recovery archive. No new workload, synthesis or performance simulation was launched during handoff preparation.

The historical supplement comes from existing results_new files in the original pipeline checkout, separate from the out-of-order freeze. Four tables are unmodified copies. The [fault extract](historical/late-fault.txt) contains the LATE_FAULT_EVIDENCE, late_fault SIGNATURE and matching architectural result lines from cva6_feasibility/core_run_all.log. [Source hashes](historical/Source-notes.sha256) identify the local reports and original log. The portable script recomputes the stage comparisons and CVA6 cycle ratio. It does not rerun HDL.

## Rebuild just the documents

From this directory run `python3 -B report.py` then `python3 -B package.py`. Document generation uses ReportLab, pypdf, Git history containing the freeze commit and Arial and Georgia TrueType fonts. HANDOFF_FONTS can select the font directory. Packaging checks every E1-E14 source against the pinned commit and verifies the output in a temporary extraction. The E15 copies live beside the report source. Use `pdftoppm` to inspect the PDFs after edits. Rebuilding does not start any experiments.
