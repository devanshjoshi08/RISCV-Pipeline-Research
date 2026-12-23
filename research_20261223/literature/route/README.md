# Do late branch redirects expose recoverable instruction translations?

**Status** — Park the two tested mechanisms. This is correct-path demand analysis, with no demonstrated IPC gain. A redirect-triggered predictor gets little extra reach from generalizing four prior lines to pages. Using physical cache tags for compact translations loses most of its coverage to replacement.

## Replay

In this folder run the following after preparing the [server edge inputs](../../frontend/SCREEN.md) and the wide predictor version from [ng_source.py](../../branches/ng_source.py). The header is pinned to SHA-256 5235d0d142c196bed60494d33fe123f964c30c9256a323a3a9327f51f9b7e5aa. The run checks both raw compressed and derived edge hashes and uses one process per trace.

```sh
python3 replay.py > redirects.csv
INCLUSION=1 python3 replay.py > victims.csv
python3 check.py
```

[LLBP](https://zenodo.org/records/13133243), 14 traces × 750,000 warmup and 2,250,000 measured macro instructions. Demand 32 KiB virtual line LRU, eight ways × 64B. Base iTLB 64 entries, 4 ways at 4 KiB, wide 128 entries, 8 ways. Huge_hi assumes 2 MiB in the high address half, huge assumes 2 MiB everywhere. Modulo 16 VPN sets in all modes. Address half is observable and process identity, mappings, permissions, invalidations, synonyms, wrong-path references, translation queues and page walks are unavailable. All 84 baseline, huge_hi and huge iTLB miss totals split by trace and address half exactly match the independent [STLB study](../../interactions/server/checkpoint.md).

Events are classified from an 8,192-entry, four-way exact-PC BTB, trained only on taken edges. An absent taken entry resets the lookahead. On a hit, reset for a mismatching TAGE-SC-L conditional, changed indirect or direct target, or mismatching 64-entry RAS. Conditional calls into Seznec's [CBP-NG predictor](https://github.com/AmpereComputing/cbp-ng/blob/2c5284ee1b3e1909d8de6808a0b809d44f6401e2/seznec_cbp2025.h) use the team's wide GH and mask fixes. Byte PC and target shifted left by two, train at 64 instructions or when the predicted conditional mismatches. Feed correct-path history for all controls including hidden NTs. Other targets use last taken target and immediate update. RAS accepts next PC within 1–15 bytes after its saved call. A reset starts the next packet. A packet ends on a taken edge, a 32B boundary, or after six macros. A late miss means one occurring in packets 0 through 7 since reset. Skip unexplained PC discontinuities as a distinct reset type. Packet distance and the optional 8 minus distance fields are arbitrary exposure proxies. There is no out-of-order schedule. Hidden branches, weak last-indirect prediction, kernel instrumentation and apparent return-stack mismatches can inflate exposure. Neither prefetch traffic nor late BTB fills are simulated.

## Results

The trigger history is unlimited per exact redirect PC. It keeps eight distinct recent lines that caused a late **translation** miss after the same trigger, moving on reuse. Only observations before the current reset may match. Block and page predictions use the identical list, so a page-only match means a previously seen page at a different line. This is an opportunity probe inspired by the recovery-path strategy of [PDIP, ASPLOS 2024](https://liberty.cs.princeton.edu/Publications/asplos24_pdip.pdf), which targets stall-causing **instruction line** misses. It does not implement PDIP. [IP-CaT, ISCA 2026](https://arxiv.org/pdf/2605.12433) uses an 8-cycle STLB and keeps page-cross prefetch translations outside its STLB. [Morrigan](https://www.pure.ed.ac.uk/ws/portalfiles/portal/228392878/Morrigan_VAVOULIOTIS_DOA07092021_AFV.pdf) targets instruction STLB misses.

| Layout | All misses | Late | Late and I$ hit | Last 4 line matches | Additional page matches |
|---|---:|---:|---:|---:|---:|
| Base | 97,747 | 38,237 | 5,188 | 17,444 | 221 |
| Wide | 59,403 | 25,696 | 577 | 11,434 | 296 |
| Huge_hi | 39,132 | 16,058 | 1,120 | 9,098 | 147 |
| Huge | 54 | 37 | 0 | 0 | 0 |

Of the 221 base incremental matches, 162 occur after indirect misses. Direction misses add only 22. Eight lines add 489 page-only matches in base. These observations do not disprove page-level compression with equal bits or other history organizations. They give little incentive to pursue a new predictor based solely on granularity.

## Can an iTLB victim point into an existing I$ tag?

Assume 4 KiB throughout. At each translation eviction a fully associative victim directory preserves a pointer to the first or latest touched cache line of that page while resident, or a full PPN as the control. A pointer must survive until reuse. With demand-only traces, no virtual aliases and no prefetch, a line of that VPN cannot return while the translation remains absent. Thus filtering absent representatives whenever the directory is queried implements immediate invalidation exactly for these assumptions. The any variant optimistically retains **all** surviving lines of each victim. It overestimates feasible coverage. This model gives free tracking of live slots, replacement invalidations, correct permissions and physical page association. An earlier [HP design](https://patents.google.com/patent/US5412787A/en) uses spare IC tag RAM rows to store complete translations.

29,050/97,747 total and 9,564/38,237 late misses had any resident representative. The last-line design reaches 4,736 late hits in 16 entries against 4,178 hits for 12 full translations. Of these 4,736 only 1,296 directly name the desired line. Charging one extra tag probe for the other 3,440 and valuing every hit at seven cycles gives +466 additive cycles across 31.5M instructions before all other costs. More slots fare worse. Last-line 32 versus full 24 gives 6,678 versus 6,741, and 128 versus 96 gives 6,933 versus 16,488. The 4:3 capacity ratio is illustrative, without a physical design or equal-area claim. The corresponding data study is independent.
