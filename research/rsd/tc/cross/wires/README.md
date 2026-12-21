# Putting adjacent-window equality in just the tag

**The address function stays identical to raw. Routed address timing still changes.** Restricting the XOR to tag bit 8 keeps the equality comparison out of the row calculation. At the typical cell corner, the worst setup requirement across the 24 short-bank read address pins changes by −4.354 to +3.482 ps relative to raw. The 16-bit history bank determines this maximum in all three tag-only layouts. The 4- and 8-bit banks each take 8.538–19.062 ps longer than raw. Every individual short bank finishes its read address earlier with tag-only than with Q, which also toggles row bit 7.

These are setup equivalents in ps at the [registered slice boundary](../layout/README.md). Each value is 1,800 ps minus the worst slack of the specified endpoints after detailed routing and OpenRCX extraction. Positive deltas mean longer requirements. The requested tag is registered separately from the row address.

| Pin plan | Raw short read rows | Q short read rows | Tag-only short read rows | Tag-only Δ vs raw | All 40 read rows Δ vs raw | Short requested tags Δ vs raw |
|---|---:|---:|---:|---:|---:|---:|
| 314 | 954.806 | 1022.386 | 952.100 | −2.706 | +4.909 | +88.113 |
| 315 | 963.246 | 1023.775 | 966.728 | +3.482 | +10.396 | +90.960 |
| 316 | 963.488 | 971.587 | 959.134 | −4.354 | +2.744 | +84.139 |

| Pin plan | Raw slice | Q slice | Tag-only slice | Tag-only Δ vs raw | Tag-only routed cell area, µm² |
|---|---:|---:|---:|---:|---:|
| 314 | 1067.093 | 1075.436 | 1084.747 | +1.654% | 4519.07 |
| 315 | 1072.393 | 1140.547 | 1096.592 | +2.257% | 4515.08 |
| 316 | 1062.539 | 1050.576 | 1082.535 | +1.882% | 4514.82 |

The longest nominal tag-only paths all end at the unchanged 64-bit bank's requested tag. Geometric mean setup overhead relative to raw is 1.931% for tag-only and 1.955% for Q. Their order varies with the pin plan. The short training address maximum changes by +117.859, +1.008 and −49.034 ps versus raw, respectively. These differences illustrate why unchanged Boolean inputs alone cannot guarantee unchanged slack. Synthesis, shared-load changes, placement and clock trees can all affect timing.

[Address and tag endpoints](addresses.csv) · [Full paths by group](paths.csv) · [Timing views](summary.csv) · [Setup deltas](paired.csv) · [Mapped costs](logic.csv) · [Routed costs](physical.csv) · [Connections](geometry.csv)

## Implementation and evidence

- [Static implementation](map.py) uses raw history and the native controller, including redirect repair and training reconstruction. For W in {4,8,16} on both ports, XOR tag bit 8 with the equality of the newest W history bits and the adjacent older W bits. Keep every row and all other tags unchanged. At one address both children now compete for the same physical slot.
- [Patch check](patchsat.py) extracts the six edits produced by [the core patch](../route/patch.py) at mode 3. SAT checks the lowered key equations against the static edits for two arbitrary 64-bit histories and two arbitrary 85-bit native keys. The [routed netlist proof](proof.py) independently checks 483 next states, 483 clock inputs and 189 outputs, with unconstrained binary register states and pins. These checks concern the key edits and the implemented slice. They exclude full-core control, loop override and simulator execution.
- A separate [structural traversal](sources.py) stops at flop outputs on all 170 key endpoints. On all pin plans only the six intended tag bits gain sources relative to raw. Every one of the 80 read and training address bits retains exactly its original set of launching flops. Q also adds sources to six row bits. [Fan-in table](fanin.csv) records every change. Structural connectivity can include paths that cannot be sensitized.
- The combinational tag-only map uses 1,111 gates, 1,746.556 µm² and 578.47 ps ABC delay. Raw uses 1,026, 1,706.124 and 557.27. Q uses 1,142, 1,680.588 and 625.00. Tag-only routed cell area increases 0.78–0.94% versus raw. The die and pin positions are fixed within each plan. All three additional routes have zero global overflow, empty router DRC files, complete extraction and connected power and ground rails.
- At the assumed 1.8 ns clock, typical and fast views meet setup and hold. **All three slow views fail both.** Extracted slow tag-only setup equivalents range from 3654.921 to 3712.111 ps, with worst hold slack −61.142 ps. The three cell corners share extracted wire parasitics. The read address loads are capture flops. Actual memory access, placement of SRAMs, full predictor updates and full-core timing remain outside this slice. Three pin plans provide a sensitivity test only.

## Verification

From this directory the following command checks the [tag-only archive](reports.json.xz), [raw and Q archive](../layout/reports.json.xz), SAT results, driver sets, endpoint coverage and all CSVs without EDA tools or network access.

```sh
python3 -B check.py
```

For a fresh run provide the same tools and pinned SoomRV checkout as [the earlier layout](../layout/README.md). Set BASE to an absolute scratch path already prepared by [that flow](../layout/prepare.sh) with the OpenROAD CLI and technology files. Set OPENROAD explicitly if using a separate executable. The flow uses two concurrent single-thread layouts at most. The scratch audit also checks every routed DEF net and SPEF terminal. It compares the new measurements against the archive.

```sh
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/prepare.sh" "$SOOM" "$BASE"
bash "$src/run.sh" "$BASE"
```
