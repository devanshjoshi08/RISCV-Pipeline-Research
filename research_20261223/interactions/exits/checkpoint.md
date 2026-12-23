# Shared exits

    make absent/.stage/ref.h
    python3 exits/run.py
    python3 exits/score.py

Use the same older repaired 192KiB TAGE-SC-L reference with delayed updates as flags. 28 CBP windows of 2.4M each, 400k warm. 14 SPEC26, 20 SPEC17, 12 GTrace and 14 server windows of 1.8M, 300k warm. Sum 146M scored macros over 88 windows. Assert all 28 CBP counts match the prior flag study.

For A followed by B within eight fallthrough instructions, learn the intervening shape from two preceding not-taken observations and require both targets observed taken and stable before this instance, delaying both by 128 macros. Reject discontinuity, intervening transfers, known data register writes, memory touches and ambiguous no-output operations. A flag-writing gap is only counted as dead if the dynamic trace at the exit overwrites flags before reading within 64 macros. This last check is hindsight. Partial x86 flags and trap observation mean it cannot certify correctness. LLBP traces lack flag writes, so exclude them from side effect conclusions per [source audit](../../audit/SOURCE_GATE.md). These are samples of currently known direct pairs only.

The interesting case is a false taken A followed by a true taken B for the same destination. The opposite error on a taken A is also counted, granting a hypothetical B prediction to the correct destination. That wrong arm is unobserved. Derive an alternate upper screen using the two-bit bias of B. No branch is actually suppressed. These opportunities are distinct from [B18](../../branches/checkpoints.md), which optimizes joint packet outcomes. [20170123798 Fig 6](https://patents.justia.com/patent/20170123798) already covers runtime optimization of multiple same-target conditionals.

|Panel|Known pairs/KI|No visible change/KI|False A taken and true B/KI|Missed A taken/KI|Missed A and B bias T/KI|
|---|---:|---:|---:|---:|---:|
|CBP|0.9054|0.0788|0.0003|0.0011|0.0002|
|Extra CBP|2.2279|0.2167|0.0039|0.0127|0.0014|
|SPEC26|1.4785|0.3944|0.0015|0.0179|0.0013|
|SPEC17|0.7640|0.0832|0.0014|0.0032|0.0017|
|GTrace|0.6069|0.0194|0.0003|0.0003|0.0002|

Last three columns apply the no-visible-change screen. Park given limited incidence even before all implementation costs.
