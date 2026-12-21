# Routed timing-closure sweep report

## Primary result

Closure requires both routed setup WNS >= 0 and routed hold WNS >= 0. A design's reported shortest closing period is the shortest tested period at which all three implementation directives close. Frequencies are exactly 1000 / period; they are not extrapolated from failed timing.

| Stages | Baseline shortest closing period (ns) | Baseline MHz | SGF shortest closing period (ns) | SGF MHz | SGF frequency difference | Mean matched directive delta (MHz) | Max implementation variation (MHz) | SGF penalty larger than variation? |
|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 6 | 8.75 | 114.286 | 8.75 | 114.286 | 0.00% | 0.000 | 3.361 | no |
| 7 | 8.75 | 114.286 | 9.00 | 111.111 | -2.78% | -2.179 | 3.361 | no |
| 8 | 8.75 | 114.286 | 9.00 | 111.111 | -2.78% | -3.299 | 3.361 | no |

Implementation variation is the larger of the baseline and SGF ranges across the three directive-specific maximum closed frequencies. The SGF timing penalty is classified as larger only when the magnitude of the mean matched directive frequency delta exceeds that variation range.

## Pass rate at every tested period

### 6-stage

| Period (ns) | Target MHz | Baseline pass rate | SGF pass rate | Baseline mean setup WNS (ns) | SGF mean setup WNS (ns) |
|---:|---:|---:|---:|---:|---:|
| 7.50 | 133.333 | 0/3 (0.00%) | 0/3 (0.00%) | -1.071 | -1.099 |
| 8.00 | 125.000 | 0/3 (0.00%) | 0/3 (0.00%) | -0.621 | -0.609 |
| 8.25 | 121.212 | 0/3 (0.00%) | 0/3 (0.00%) | -0.356 | -0.284 |
| 8.50 | 117.647 | 1/3 (33.33%) | 1/3 (33.33%) | -0.153 | -0.106 |
| 8.75 | 114.286 | 3/3 (100.00%) | 3/3 (100.00%) | 0.079 | 0.026 |
| 9.00 | 111.111 | 3/3 (100.00%) | 3/3 (100.00%) | 0.164 | 0.120 |
| 9.25 | 108.108 | 3/3 (100.00%) | 3/3 (100.00%) | 0.266 | 0.279 |
| 9.50 | 105.263 | 3/3 (100.00%) | 3/3 (100.00%) | 0.442 | 0.097 |
| 10.00 | 100.000 | 3/3 (100.00%) | 3/3 (100.00%) | 0.814 | 0.965 |
### 7-stage

| Period (ns) | Target MHz | Baseline pass rate | SGF pass rate | Baseline mean setup WNS (ns) | SGF mean setup WNS (ns) |
|---:|---:|---:|---:|---:|---:|
| 7.50 | 133.333 | 0/3 (0.00%) | 0/3 (0.00%) | -1.121 | -1.185 |
| 8.00 | 125.000 | 0/3 (0.00%) | 0/3 (0.00%) | -0.654 | -0.683 |
| 8.25 | 121.212 | 0/3 (0.00%) | 0/3 (0.00%) | -0.475 | -0.395 |
| 8.50 | 117.647 | 1/3 (33.33%) | 0/3 (0.00%) | -0.072 | -0.216 |
| 8.75 | 114.286 | 3/3 (100.00%) | 2/3 (66.67%) | 0.090 | 0.051 |
| 9.00 | 111.111 | 3/3 (100.00%) | 3/3 (100.00%) | 0.137 | 0.128 |
| 9.25 | 108.108 | 3/3 (100.00%) | 3/3 (100.00%) | 0.207 | 0.170 |
| 9.50 | 105.263 | 3/3 (100.00%) | 3/3 (100.00%) | 0.488 | 0.303 |
| 10.00 | 100.000 | 3/3 (100.00%) | 3/3 (100.00%) | 0.808 | 0.650 |
### 8-stage

| Period (ns) | Target MHz | Baseline pass rate | SGF pass rate | Baseline mean setup WNS (ns) | SGF mean setup WNS (ns) |
|---:|---:|---:|---:|---:|---:|
| 7.50 | 133.333 | 0/3 (0.00%) | 0/3 (0.00%) | -0.946 | -1.143 |
| 8.00 | 125.000 | 0/3 (0.00%) | 0/3 (0.00%) | -0.502 | -0.547 |
| 8.25 | 121.212 | 0/3 (0.00%) | 0/3 (0.00%) | -0.165 | -0.355 |
| 8.50 | 117.647 | 2/3 (66.67%) | 0/3 (0.00%) | -0.033 | -0.177 |
| 8.75 | 114.286 | 3/3 (100.00%) | 2/3 (66.67%) | 0.118 | 0.019 |
| 9.00 | 111.111 | 3/3 (100.00%) | 3/3 (100.00%) | 0.339 | 0.196 |
| 9.25 | 108.108 | 3/3 (100.00%) | 3/3 (100.00%) | 0.468 | 0.371 |
| 9.50 | 105.263 | 3/3 (100.00%) | 3/3 (100.00%) | 0.712 | 0.535 |
| 10.00 | 100.000 | 3/3 (100.00%) | 3/3 (100.00%) | 1.060 | 0.856 |

## Reproducibility and validity

- Vivado 2024.2; part xc7a35tcpg236-1.
- 6-, 7-, and 8-stage baseline and SGF RTL from commit 8a5296c67ff3bc5e025b548ee0c80782f1cf7bd7.
- SGF CONF_FILTER=0, verified by the PowerShell driver before Vivado starts.
- Three matched implementation settings at each period: default, explore, and wlblock.
- Total successful, fully routed implementations: 162/162.
- Full run-level metrics, utilization, worst setup endpoints, and hold results are in timing_runs.csv; aggregates are in timing_summary.csv.
- Each design is synthesized once at 7.50 ns. Each directive creates one 7.50 ns opt_design/place_design checkpoint, and every tested period independently runs route_design from the same matched placement starting point.
- All 162 check_timing reports have zero no_clock, constant_clock, unconstrained_internal_endpoints, multiple_clock, loops, and latch_loops findings.
- This is an out-of-context internal clock-to-clock comparison. The top-level clock has no board-specific HD.CLK_SRC, and reset/debug ports intentionally have no I/O delays, so these results are not board-level I/O timing signoff.
