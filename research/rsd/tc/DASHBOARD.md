# Branch history research dashboard

**Hold the IEEE Transactions on Computers submission.** The encoding preserves information at a fixed fetch address. It has yet to deliver a reliable speedup against an equally provisioned loop predictor. No manuscript has been started.

[Compare 68 programs and timing](cross/results.html) · [Research report](cross/README.md) · [Decisions](DECISION.md) · [Experiment log](LOG.md) · [Reproduction](cross/REPRODUCE.md)

| Question | Current evidence |
|---|---|
| Does short history help? | [On six longer, previously unseen RV32 applications](cross/external/README.md), adjacent equality saves 0.04735% cycles vs exit-only loop support, with three wins and three losses. Two programs account for 417 of 421 errors saved. The original 45 regress 0.05272%. |
| Is the comparison fair? | [24,832-bit limit](second/loop/README.md), 96-entry three-way loop predictor and an extra-history-bit control. Removing Quadsort leaves 0.000085% body advantage over the extra bit. The older [TAGE-SC-L test](second/reference/README.md) used different readouts. |
| What survived proof review? | [83 of 136 wire pairs](cross/inverse/README.md) carry two independent flags at W=16. [Static accuracy can improve while counters regress](cross/cycles/README.md). [Prior work](cross/audit/SHORT.md) already compares adjacent windows. Priority remains open. |
| What failed? | [Tag-only lost on all six](cross/robust/README.md). Adding two flags lost in every cohort against exit-only. [One delayed counter update](cross/first/README.md) reverses a prior program comparison. |
| What is the cost? | [Twelve routed slices](cross/README.md#can-the-clock-absorb-the-logic) across three pin plans. Q changes typical setup by −1.13% to +6.36%. Its six-program break-even period margin is +0.04737%. All slow views fail. Full-core and SRAM timing are open. |

**Closed investigation.** [60 retention replays](survival/README.md) found that 24,721 of 48,156 replacements preceded any regular winning use. Reusing the displaced sign increased errors in every tested configuration, even on first use only. Deprioritize further history work. The research search now includes independent branch-prediction and speculative-execution mechanisms.

**Archive.** [Earlier 62-program SoomRV study](second/results.html) · [Exact long-bank bound](second/independent/TAG_BOUND.md) · [45 RSD applications](results.html) · [RSD memory interaction](admission/memory/README.md) · [Independent causal review](cross/review/README.md).
