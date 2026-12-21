# Perceptron update identity on a_int

**The released predictor consumed another dynamic branch's feature indices on 267,887 of 293,144 measured execution callbacks.** All numbers below refer to the [Cambridge source and pinned engine](../../BASELINES.md) on one complete 2.4M-instruction pilot window with the corrected scheduling calendar. This is a diagnostic of pairing, independent of whether a different pairing improves accuracy.

| Population | Conditional predictions | Callbacks | Different sequence | Different PC | Different index vector | Training path | Training with different indices | Also opposite outcome |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| First 400k | 16,906 | 16,906 | 12,398 | 11,246 | 11,309 | 1,873 | 1,064 | 818 |
| Remaining 2M | 293,183 | 293,144 | 268,503 | 197,679 | 267,887 | 172,095 | 160,606 | 80,532 |
| Full | 310,089 | 310,050 | 280,901 | 208,925 | 279,196 | 173,968 | 161,670 | 81,350 |

The measured population uses the executing branch's architectural position. Thirty-nine conditional callbacks remain pending at end of input. A training-path entry satisfies the code's guard for attempting weight updates. A saturated weight may stay unchanged. The last column compares the supplied outcome with the eventual outcome of the branch whose indices were popped. No inference about contest scoring, the number of changed predictions or the performance of another predictor follows.

## Checks

In the archive, `idioms/perceptron.h` lines 1007–1026 enqueue indices during speculative history update. Lines 1048–1075 consume the oldest record. Despite the method name `onBranchCommit`, the call in `my_cond_branch_predictor.h` comes from the adapter's conditional execution callback. The adapter separately looks up arbiter information using the current identity. [The engine](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L339-L373) dispatches equal-cycle executions in insertion order.

[observe.py](observe.py) adds side records to an isolated build. At each callback it compares the actual popped indices with the executing branch's own saved eleven indices. The monitor never changes the chosen training record. [verify.py](verify.py) independently sorts the ordinary run's conditional events by execution time then piece sequence, cuts at last fetch and checks every observed callback, FIFO identity, stored PC and supplied direction. The monitored and unmodified logs and timing streams match byte for byte. [Hashes](hashes.txt) pin the raw evidence. The offline check reconciles [joint counts](joint.csv) with [summary.csv](summary.csv) and checks ordinary run digests and prediction counts against the released-run archive. Callback-zero rows count predictions and callback-one rows count executions.

Run from this directory. For full verification use the variables and directories from [the build instructions](../../BASELINES.md) and a fresh destination.

```sh
python3 -B verify.py
python3 -B observe.py "$CALENDAR" "$work/cbp2025-pip.tar.xz" "$FIRST/int.gz" "$work/observed"
python3 -B verify.py "$work/observed" "$work/pipA/a_int"
```

The full check pins this machine's output using Apple Clang 21.0.0. A different host compiler or standard library can affect reproducibility, including library random-distribution implementations.
