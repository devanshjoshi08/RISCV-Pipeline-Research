# Routed timing-closure sweep

This package performs matched routed timing-closure measurements for the 6-, 7-, and 8-stage baseline and SGF designs without modifying RTL. It targets Vivado 2024.2 and `xc7a35tcpg236-1`; SGF `CONF_FILTER` is verified as `0` before execution.

From the repository root, the complete resumable 162-run experiment is one command:

```powershell
& '.\results_new\timing_closure_sweep\run_timing_sweep.ps1' -Mode All
```

For a one-run driver check first:

```powershell
& '.\results_new\timing_closure_sweep\run_timing_sweep.ps1' -Mode Smoke
```

Each design is synthesized once using the strictest 7.50 ns constraint. Each implementation directive creates one `opt_design`/`place_design` checkpoint at 7.50 ns. Every tested period independently opens the matching placed checkpoint, replaces the clock with the requested period, and runs `route_design`. This gives every period in a directive the same placement starting point while retaining three independent matched placements, and every reported case is separately routed. Completed cases have a `completed.ok` marker, so interrupted runs resume rather than repeating them. The PowerShell driver also relaunches Vivado automatically when the Windows process exits after recording resumable progress.

The three matched implementation settings are:

- `default`: place `Default`, route `Default`
- `explore`: place `Explore`, route `Explore`
- `wlblock`: place `WLDrivenBlockPlacement`, route `NoTimingRelaxation`

The primary closure criterion is routed setup WNS >= 0 and routed hold WNS >= 0. Checkpoints are intentionally not retained per routed case; raw timing, utilization, route, and timing-coverage reports are retained.

This is an out-of-context internal core comparison. Every run has zero unconstrained internal endpoints, zero missing internal clocks, zero multiple-clock endpoints, and zero combinational or latch loops. The top-level clock has no board-specific `HD.CLK_SRC`, and reset/debug ports intentionally have no I/O delay constraints, so the results are not a substitute for board-level I/O timing signoff.
