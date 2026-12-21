# Reproducing the exception-allocation tests

First follow the [main setup](../README.md), including `run/build.sh`, the earlier 37 RV32 applications and `in_core/prepare.py`. Keep the original simulator in its scratch directory. The new scripts clone its build directory locally, regenerate the three C++ table variants and relink the simulator. Paths must be absolute. Run these commands in the tc directory. In this example the eight-program transfer set is separate from the earlier eleven in `$fresh`.

```sh
transfer="$w/application-transfer"
bash transfer/reproduce.sh "$w/core/Processor" "$transfer" "$w/transfer-sources"
bash admission/all.sh "$w" "$old" "$extra" "$extended" "$unseen" "$fresh" "$transfer"
python3 -B admission/score.py cycle | cmp admission/results.csv -
bash admission/conflict.sh | cmp admission/conflict.csv -
```

See the [trace procedure](TRACE.md) and [standalone mapping](cost/README.md). For the full training-side simulator there is no change to the RTL lookup path. The training logic here is C++ used with an RTL core. The separate compact-TAGE RTL runs only check the ordinary policy.

The archives contain the original simulator log, serial output, image digest and complete register dump. Use [archive.sh](archive.sh) in a fresh disposable output checkout to package the results. [audit.py](audit.py) verifies the registers, counts, setup flags, policy modes, instrumentation and image hashes, and rederives the result files. The policy is fixed per process. It never changes in response to performance.

| CSV | Inputs and policy | Runs |
|---|---|---:|
| stale | Initial attempt, identical to the unmodified controls | 270 |
| development | 37 exposed programs with suppression and 12 controlled inputs, including off-policy replays of those 12 | 270 |
| back | Same 37 programs and 12 controls with fallback | 246 |
| transfer | Eight additional programs with ordinary and suppression training | 96 |
| transfer_back | Same eight with fallback | 48 |

## Stale-build control

The first relink left the baseline executable intact. Make reported the file up to date after a same-second copy and patch. The new marker was absent in the logs. Every simulator output row matched the earlier unmodified control. The `admit_*` archives and [stale.csv](stale.csv) preserve all 270 rows from this attempt. They receive no credit as treatment observations. The corrected build moves aside both object and executable in the disposable clone before linking and checks for the policy string. The launcher's setting now has to agree with the marker and service count in every archived run. Clean reproduction deliberately omits recreating the stale-build failure.
