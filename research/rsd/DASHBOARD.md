# RSD branch prediction dashboard

**20 December 2026 · Bounded contribution validated · IEEE Transactions on Computers manuscript on hold**

A 30-bit history can distinguish up to 157 repeating directions and still recover the latest 29 outcomes. The [formal proof](proof/README.md) and [capacity bound](audit/e28.md) establish that 157 is the maximum under the stated recovery conditions. The [prior-art review](literature/e23-priority.md) narrows the claim to this encoding and update rule.

| Matched comparison in out-of-order RSD | Cycles, geometric mean | Wins / ties / losses | Direction misses |
|---|---:|---:|---:|
| Compact TAGE, 26 programs | **−1.022%** | 12 / 10 / 4 | −4,198 |
| Same with rotating memory clears | −1.003% | 12 / 9 / 5 | −3,812 |
| GEHL, 26 programs | **−0.771%** | 15 / 6 / 5 | −2,976 |

Each row compares encoded versus raw history with 4,096 predictor bits, equal 30-bit checkpoints and fixed clock. All three gains survive removing any one program. [Independent audit](audit/e30.md) · [Hardware verification](e29/README.md) · [Per-program numbers](discovery/programs.csv)

* **Limits.** A dedicated speculative loop predictor beat the standalone design. Simpler counters beat the GEHL variant. Five sites account for 89% of the transfer error reduction. Later x86 regions regress at the smallest budget. [Full decision](DISCOVERY.md)
* **Abandoned.** [Redirect filter](PRIOR_DASHBOARD.md), [chooser explanation](e19/README.md), [sparse correction](e20/README.md) and [ten-bit counter](audit/e22.md).
* **Status.** No jobs pending. [Mapped logic](synthesis/FULL.md) adds an estimated 0.96% area. Integrated timing and longer independent RISC-V runs remain the next tests before broadening the claim.

[Plan](PLAN.md) · [Reproduction and logs](discovery/README.md) · [Checks](check.sh)
