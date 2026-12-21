# Confirm a memory conflict before learning a permanent wait

**The four-request filter reduced geometric-mean cycles in all four direction settings. The median change against native learning was zero in each.** Two of the four averages change sign when a single program is omitted. This is a post hoc test on 45 previously examined programs, motivated by the [GSM intervention](../../admission/memory/README.md). The [plan](PLAN.md) fixed one design and the comparisons before building it.

## Policy and cost

The [RTL](recent.sv) remembers the indices of the four previous memory-dependence training requests. A request sets the ordinary permanent wait bit if its index appears in that log. Every request then enters the log, including a repeat or a suppressed write. Idle cycles do nothing. Recovery preserves the log. Reset clears it. A different load mapping to the same 10-bit index counts as a repeat. Two consecutive requests can be arbitrarily far apart in cycles.

All settings have the same 1,024-bit logical wait table and 44 auxiliary bits. Each auxiliary entry holds a valid bit and a 10-bit index. Four comparisons and a reduction gate the existing registered write path. No additional table port is used. The native mode maintains the log but always permits training. The rotating mode reuses its low 16 bits to attempt one clear every 64 cycles, with priority for training. Standalone native and rotating designs would need only 0 and 16 extra bits, respectively. This compares equal provisioned storage on a common engine. Area, timing and power remain unmeasured.

## Fixed branch predictor

Entries give 100 × (geometric mean of confirmation cycles divided by control cycles − 1), weighted equally across programs. Negative values mean fewer cycles. The last three columns compare against native learning. Raw uses history mode 30 and P12 uses 38. Compact TAGE is ct and the three-way loop design is cl.

| Direction setting | vs native | vs rotating | Faster / tied / slower | Extra memory recoveries | Range omitting any one program |
|---|---:|---:|---:|---:|---:|
| ct raw | −1.133% | −0.526% | 16 / 12 / 17 | 150 | −1.239% to +0.0003% |
| ct P12 | −1.372% | −0.337% | 18 / 13 / 14 | 218 | −1.443% to −0.247% |
| cl raw | −0.213% | −0.316% | 20 / 12 / 13 | 220 | −0.378% to −0.051% |
| cl P12 | −0.060% | −0.125% | 17 / 13 / 15 | 195 | −0.110% to +0.061% |

The all-program criterion in the plan passed. A general benefit on individual workloads or groups remains unsupported. The subsequent eleven regressed by 0.359% for ct raw and 0.017% for cl P12. The final eight regressed by 0.169% for cl P12. Confirmation improved the other three final-eight averages. Removing GSM turns cl raw on the remaining seven from a 0.212% improvement on eight to a 0.810% regression.

- **Largest saving.** On `matmult-int` both ct histories make one request at index 454 after 64,681 retirements. Suppressing that request saves about 40.11% of cycles. Removing the program leaves +0.0003% on ct raw and −0.247% on ct P12. Neither cl run reports a request.
- **Largest regression.** On `bitonic` cl raw, cycles rise from 203,424 to 218,313 (+7.319%) and direction errors increase by 729. Native training writes 492 and later 509. Confirmation delays 492 until its second request and never sees 509. The memory recovery count is unchanged. Changing the training policy can change subsequent requests and branch learning.
- **Sensitivity to the direction table.** On `ud`, confirmation adds 1.802% to both ct runs and saves about 5.235% on both cl runs. Omitting this one program reverses the all-program cl P12 average.

## Effect on the branch comparison

| P12 vs raw | Native | Rotating | Confirmation | Programs reversing sign from native to confirmation |
|---|---:|---:|---:|---:|
| ct | −0.476% | −0.906% | −0.717% | 9 |
| cl | −0.083% | −0.122% | +0.070% | 8 |

A reversal requires strict opposite signs. These comparisons hold memory policy fixed within a pair. Confirmation improves the ct comparison and reverses the cl average. The filter does not establish an advantage for P12 across both predictor organizations.

On [GSM](gsm.csv), ct P12 goes from 889,103 to 831,793 cycles. The original request for 14 at 536,517 retirements disappears. Confirmation instead sees a first request at 966,267 and accepts the second at 1,065,872. The two cl histories each suppress one request at 536,517. No ct raw run requests 14 under confirmation. The original hypothesis of avoiding a permanent GSM wait throughout ct P12 was too strong. Earlier training decisions change when later conflicts occur. The ct P12 advantage over ct raw under confirmation is 5.183% on GSM and 0.613% on the other 44 programs combined.

## Evidence

The [new runs](memory.tar.xz) contain 12,944 confirmation requests across 180 jobs. Of 11,627 admitted writes, 10,810 match the immediately preceding request, 567 the second, 175 the third and 75 the fourth. Repeated writes can target an already-set bit. The 44 no-request jobs reproduced native logs. Sixteen control replays reproduced the original results on the common engine. The standalone RTL test passed 217 input checks and a complete rotation wrap. Icarus reports a conservative sensitivity list for one combinational block and runs the full test.

[All 540 results](results.csv) · [Policy effects by program](effects.csv) · [Scores and omission ranges](scores.csv) · [History reversals](reversals.csv) · [Decision counts](decisions.csv) · [Replay and offline checks](REPRODUCE.md)
