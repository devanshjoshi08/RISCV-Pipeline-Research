# How early does the address arrive?

**The measured window is usually three cycles before branch execution on SMAZ, but only one cycle before the selected load data.** Compare any speculative lookup with a direct path from the load result buffer to a comparator. There is no speedup measurement here.

The [plan](PLAN.md) uses a passive C++ relink of the matched SoomRV build with `+loop_rule=1 +window=0`. The [current load controls](../load/CONTROL.md) motivated adding two value-reuse rows and checking actual co-operand timing. These three exposed long inputs were selected after viewing eligibility. All retirement checks passed and ordinary output exactly matches [baseline logs](../load/captures.tar.xz) after deleting their extra MISS lines. Cycles were 2,681,875 on SMAZ, 1,990,165 on quadsort and 1,954,888 on tinyregex. The default analysis keeps only retiring direct-load branch direction misses, including the most recent producer within 32 instructions as in [reuse.cc](../load/reuse.cc).

## Measured opportunities

The first three numeric timing columns count events where inputs are available at least that many cycle numbers before baseline branch execution. The final column compares availability of lookup inputs with the exact current load comparison inputs. Counts do not model comparator, memory, invalidation, bypass or redirect latency.

| Input and covered subset | Misses | Lookup ≥3 | Lookup ≥4 | Current data ≥2 | Lookup precedes current data by ≥2 |
|---|---:|---:|---:|---:|---:|
| SMAZ full predicate | 41,937 | 41,551 | 2,838 | 41,714 | 368 |
| SMAZ predicate 128 lag 64 | 6,878 | 6,821 | 225 | 6,832 | 53 |
| SMAZ value 128 lag 64 | 13,159 | 12,831 | 393 | 12,918 | 45 |
| tinyregex full predicate | 487 | 487 | 65 | 487 | 4 |
| tinyregex predicate 128 lag 64 | 52 | 52 | 37 | 52 | 0 |
| tinyregex value 128 lag 64 | 55 | 55 | 39 | 55 | 0 |
| quadsort all covered subsets | 0 | 0 | 0 | 0 | 0 |

On SMAZ, 41,567 of the 41,937 full cases select the true load result one cycle after the full address. On 38,392 the registered data bus precedes branch execution by one cycle. On 20,848 the load retires *after* branch execution. Branch retirement itself is at least three cycles later than execution in every retained case. Retirement timing alone is a poor proxy for prediction opportunity.

Even without a prior match, the exact selected-data inputs precede execution by at least two cycles on 45,086/50,916 direct misses on SMAZ, 1,076/3,035 on tinyregex and 7/18 on quadsort. A comparison path would need to associate both operands and branch metadata, form the corrected target, respect older redirects and avoid forwarding speculative results past recovery. Its own delay and fanout could consume the margin. If an added path needs two full cycles before presenting a comparable redirect request, it needs a lead of **at least three** for a strict advance.

## Definitions and checks

[Observer](probe.hpp) samples settled signals after each tick. It clears one slot per valid rename sequence number on nonredirect cycles, then keeps the latest observed timestamps for the retained generation through guarded commit. Squashed generations are discarded. The existing core checks sequential retirement, rename identity, predicted direction and ROB updates. [Join](join.py) checks every executed retiring conditional against the baseline miss sequence and every retained load address against reconstructed architectural operands. It adds previous training ordinals to the unchanged lookup logic. [Event evidence](events.csv.xz) contains all 53,969 direct misses, one-based ordinals and PCs in bytes.

- `ag` is AGU.sv's registered full addressed load output, beyond the early 12-bit path. `sel` is the shifted and extended combinational `resultUOp_c` with valid paired flags in LoadResultBuffer.sv. Earlier raw cache or forwarding data may exist. `wb` is the actual physical result bus driving RF write and forwarding in Core.sv. Every retiring load with nonzero destination matches its committed tag, data and `wb = sel + 1`.
- `rn` is observed branch rename. `other` uses the last architectural writer's observed physical result tick, rename for an immediate tag, or zero for an initial register. Earlier ALU bypass may improve this proxy. `ex` observes the two conditional EX ports and corresponding branch provider in IntALU.sv. BranchSelector.sv registers the winning redirect on the following edge. `ret` and `load_ret` are harness retire times.
- [Summary](summary.csv) fields ending in `_geK` count gaps ≥K cycles. Address and address plus rename use the indicated latest input. Lookup readiness (`ready`) takes the maximum of address, rename, other and previous matching training branch retirement. For `all` omit the previous branch. Current data (`select`) uses the maximum of selection, rename and other. `write` uses registered data instead. Each gap ends at EX except `ret_minus_ex` and `select_minus_ready`, which subtract the named inputs directly.
- Lag 64 is a model delay in architectural instructions. Previous retirement checks only the matching entry. A live implementation may have different replacement and update order. The store filter still assumes correct-path byte versions and instantaneous knowledge of prior stores. Co-operand routing, physical table access and correction safety remain untested. No inference about mis-speculation or energy follows.

## Reproduction

Run `python3 -B check.py` from here offline. This verifies the event digest, dynamic miss membership, chronology, counts against [programs.csv](../load/programs.csv) and every summary field. It cannot reconstruct all RTL signals without the compiled model. [Observed hashes](observed.sha256) identify the actual run. For a fresh capture in a disposable copy of this directory with neighboring studies intact, run the following commands. The join rewrites events.csv.xz.

```sh
model=/tmp/tc-cross.yYVNyBxk/window/matched
apps=/tmp/tc-cross.yYVNyBxk/apps/batch
bash run.sh "$model" "$apps" measure
python3 -B join.py measure "$apps"
python3 -B check.py
```
