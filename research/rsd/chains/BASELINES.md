# A reproducible CBP 2025 comparison

**Use Cambridge PIP as the complementary implementation and the supplied large TAGE-SC-L as the capacity control.** The [workshop program](https://ericrotenberg.wordpress.ncsu.edu/cbp2025-workshop-program/) links both history-based and data-dependent submissions. After the [load](loads/README.md), [address](launch/PLAN.md) and [waiting](waiting/PLAN.md) screens, the useful question is which costly dynamic mistakes persist when the predictor can also exploit tracked instruction idioms and a perceptron. [The comparison plan](modern/PLAN.md) measures that overlap with each predictor's own timing. Neither sharing an input stream nor agreeing on an error establishes that the same hardware change could fix it.

## Obtainable source and scope

[Mose et al., PIP](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final19-Mose.pdf) report 3.47 MPKI and 148 wrong-path cycles per thousand instructions on their training traces. Their scaled stand-alone TAGE-SC-L is competitive. Those numbers do not predict our short-window results.

The [Cambridge deposit](https://doi.org/10.17863/CAM.119036) provides the [source archive](https://api.repository.cam.ac.uk/server/api/core/bitstreams/6b6178c8-19eb-4a0c-b2e8-fe1e0bc522e9/content) with a University of Cambridge 2025 BSD-3-Clause LICENCE. Keep the adapter's Arm notice too. All 18 code and build files were byte-identical to the [workshop ZIP](https://drive.google.com/file/d/1eUJh-lIT37dmROdByl9KMlD4KukTbF52/view?usp=sharing) after removing the wrapper directory and skipping AppleDouble metadata. Use the deposit for the accompanying license. No redistribution of those sources is required here.

[Seznec's 2025 TAGE-SC](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final37-Seznec.pdf#page=5) is a separate 1,568,807-bit design. Its [public submission](https://drive.google.com/file/d/14EJlnzk_avmiaYMNSRUGpPf7DLCAdJBq/view?usp=sharing) contains an Arm-licensed adapter and a predictor header with no explicit license in that archive. I also found no explicit predictor license inside the [RUNLTS](https://drive.google.com/file/d/1VcjlfeyKgEqgwvUhXWGCeT4Nul8oGlkO/view?usp=sharing) or [Ros](https://drive.google.com/file/d/1XmcnL6HTY1Jiuckewk0-sKLLrmQpav5c/view?usp=sharing) workshop ZIPs. The pinned engine's [large 2016-derived predictor](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l_192kb.h) prints 1,559,831 bits and retains a loop component. Label it separately.

## What actually runs

PIP tracks counted loops and zero-terminated strings using decode, address-generation and execution callbacks. The conditional lookup can honor an idiom prediction or arbitrate between TAGE-SC-L and a multiperspective perceptron. The [CBP interface](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/bp.cc#L76-L119) supplies actual direction to the speculative callback and resumes correct-path fetch after a miss. [Execution callbacks](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L339-L373) can arrive out of order.

| Released PIP startup accounting | Bits |
|---|---:|
| TAGE-SC-L including loop | 1,048,813 |
| Perceptron | 310,110 |
| Arbiter | 272 |
| Idiom trackers together | 63,022 |
| Micro-op tracker | 149,899 |
| **Total** | **1,572,116** |

This is 191.909 KiB, 748 bits below 192 KiB. [Appendix A](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final19-Mose.pdf#page=5) prints ten fewer bits for the micro-op tracker and total. The active configuration has roughly 128 KiB of TAGE-SC-L and eleven perceptron tables (nine of 4096 entries and two of 2048), consistent with the appendix's table dimensions. The paper also mentions 64 KiB, 37 features and ten tables in different passages. Pin the code. The [contest rules](https://ericrotenberg.wordpress.ncsu.edu/cbp2025/) exempt saved prediction-time information. The size printout excludes pending contexts and gives no access latency, port count, energy or recovery cost.

Two callback details warrant the [separate controls](modern/CONTROLS.md). The published rules permit using the actual outcome in speculative branch/path history and prohibit using it for prediction-table updates there. In the deposited version, `idioms/idiom_tracker.cc` lines 308–357 can adjust confidence and preferences from that outcome when a tracker matches. Lines 272–289 consult them in later selection. This timing merits sensitivity testing. The observation concerns the released source on this engine and makes no determination about contest evaluation. Independently, the perceptron consumes a prediction-order queue at execution. [The callback audit](modern/audit/README.md) measures the resulting identity disagreement.

## Reproduce

From this directory, set `CALENDAR` to a [corrected instrumented engine](scheduler/rebuild.py) built from the [pinned simulator](frontier/build.py), and `FIRST` and `LATER` to the [first](../cbp-time/windows.csv) and [later](../cbp-later/inputs.csv) input directories. The build retains the library, uses C++17 with optimization and the release assertion setting for PIP, and skips AppleDouble files. Use separate run directories because timing output is relative to the working directory.

```sh
work=$(mktemp -d)
curl -fsSL https://api.repository.cam.ac.uk/server/api/core/bitstreams/6b6178c8-19eb-4a0c-b2e8-fe1e0bc522e9/content -o "$work/cbp2025-pip.tar.xz"
echo "7d59ed358f489bb13700ff972d09680680506d801599dfb4767479cf3ece3236  $work/cbp2025-pip.tar.xz" | shasum -a 256 -c -
python3 -B modern/build.py "$CALENDAR" "$work/cbp2025-pip.tar.xz" "$work/build"
JOBS=1 python3 -B frontier/run.py "$work/build/pip" "$work/pipA" "$FIRST" "$LATER"
JOBS=1 python3 -B frontier/run.py "$work/build/large" "$work/largeA" "$FIRST" "$LATER"
```

The unmodified PIP build completed the upstream integer sample (997,301 instructions) and a full first integer window. Count each 2.4M-instruction window after 400k warmup, including the final drain in cycles. Both pilot windows per category have already informed earlier screens.
