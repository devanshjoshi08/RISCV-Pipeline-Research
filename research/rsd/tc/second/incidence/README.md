# Independent check of the fixed 32-bit history projection

## Exact scope and costs

Fix the halfword fetch address and any newest 24 bits, even when those 24 bits do not repeat. Extend toward older bits by copying bit j−12 to j for j from 24 through 63. Take this nominal extension, the 40 possible isolated deviations and the 40 deviations propagated through all older positions in one residue class modulo 12. The last 12 propagated deviations each have only one position. This leaves 69 distinct tails. For any fixed retained prefix, their differences are independent of its contents.

In the [native hash](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L59-L82) the 32-bit bank XORs each byte into its eight-bit index. With the address and recent bits fixed, changing the projected byte changes the index by exactly their XOR difference. All other inputs cancel. Hence checking the images of the 69 deviation masks suffices for **every** retained prefix and address. The [independent enumeration](proof.py) imports the [columns](../fold/columns.json) and constructs the masks directly.

| Map | Distinct indices | Colliding unordered pairs | Largest class | Direct taps | Largest XOR row |
|---|---:|---:|---:|---:|---:|
| Identity | 9 | 1,386 | 53 | 8 | 1 |
| Stride | 9 | 1,102 | 47 | 8 | 1 |
| Code | 69 | 0 | 1 | 76 | 10 |
| Shuffled | 59 | 11 | 3 | 76 | 10 |

For any eight-output linear byte map, separating nominal and all isolated deviations requires 40 distinct nonzero columns. The 40 lightest nonzero eight-bit vectors have total weight 8×1 + 28×2 + 4×3 = **76**. Thus one output must depend on at least ⌈76/8⌉ = **10** older inputs. Code attains both bounds while also separating the propagated cases. Its row weights from least-significant bit upward are 10, 10, 9, 10, 9, 9, 10, 9. For XOR trees with no sharing this gives 68 binary XOR operations and a balanced maximum depth of four before the native hash. Taps count matrix entries. Sharing, combining the byte with the existing index computation, routing and cell selection change realized cost.

The restriction is essential. Code columns 24 and 25 XOR to column 27. A two-bit deviation can therefore alias an isolated deviation. All four maps have rank eight on arbitrary forty-bit tails, so exactly 2³² tails project to each byte for each prefix. When the projected word agrees, both index and tag agree.

## Measuring actual incidence

Only ordinary identity runs supply [write records](../fold/patch.py). The [predictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L167-L175) uses a halfword fetch address and the prediction saved for the packet. Its [write history](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L238-L268) may include an earlier prediction in the same packet. Each write supplies a candidate key to the 32-bit bank. Its provider and replacement decisions are unobserved here. A write record alone does not establish a bank hit, allocation or committed direction miss.

The [checker](check.py) groups records separately within each program by fetch address and exact newest 24 bits. It classifies older tails as nominal, isolated only, propagated only (chain), both (overlap), or outside. Family-only rows exclude the last group *before* computing any collision or majority count. All rows use the same observed identity tuples for the four offline projections. The whole-program columns instead come from the corresponding executed configuration. Their values repeat across scopes.

* A multiple context contains at least two distinct observed tails. Within one such context an alias combines different tails giving the same projected byte. The pair count counts distinct tails without frequency weights. Event counts include every record in such bins.
* For any partition the static error floor is the sum over bins of the smaller of the two outcome counts. This is an empirical optimum for one fixed answer per bin using all labels. The full floor uses address and 64 bits. The recent floor keeps the address and newest 24 bits. The projected floor adds the projected byte. Its excess over the full floor counts extra mistakes forced by merging tails under this specific static rule.
* A split bin has positive excess. Split events and split wrong count all records and saved-packet disagreements in such bins. Ties in one tail need not create excess. A packet predictor can already distinguish exceptions through other banks, time, counters, or update state.
* The native floor instead groups by the actual eight-bit index and nine-bit tag of the projected 32-bit bank. It allows different addresses and recent words to collide. Its increase over the projected floor is reported separately. Both static measures ignore direct-mapped eviction, training lag, alternate choice and other banks. They bound only fixed-answer rules on their respective keys.

## Observations on the 45 programs

The identity logs have 4,304,668 write records and 4,304,673 retired conditional branches. The write count is one lower in each of ud, libcsv, cjpeg_transupp, gsm_dec and khash. Totals of 97,156 packet disagreements and 97,156 retired direction errors happen to agree. The counts alone do not establish event-level alignment.

Of 1,243,102 family records, 1,157,225 are nominal, 24,391 isolated only, 31,965 propagated only and 29,521 qualify both ways. They account for 7,348 of the 97,156 packet disagreements, including 6,597 on nominal histories. Only 514 of 6,079 family contexts contain multiple tails.

| Map | Family alias pairs | Family projected floor | All projected floor | All native floor | Executed direction errors |
|---|---:|---:|---:|---:|---:|
| Identity | 24,363 | 6,063 | 64,950 | 81,990 | 97,156 |
| Stride | 24,637 | 6,157 | 44,169 | 66,907 | 99,520 |
| Code | 0 | 5,258 | 24,328 | 56,189 | 100,932 |
| Shuffled | 2 | 5,258 | 23,976 | 55,085 | 100,338 |

The [raw counts](incidence.csv) give a full-address/full-history floor of 5,258 in the family and 19,929 overall. Identity's excess of 805 in-family occurs in bins with only 141 packet disagreements among 12,042 records. The model's static distinction does not imply that 805 actual mistakes are available to fix. Both observed in-family shuffled collisions occur in huffbench and cover 338 records with one packet disagreement. Neither raises the empirical floor.

The [paired comparisons](agreement.csv) show an identical in-family projected floor for code and shuffled on **all 45** programs. Their executed direction counts differ on 34. Relative to identity, code improves the family projected floor on 14 programs. Six of these improve in execution and eight worsen. Across all tails code lowers the projected floor on 36 programs, of which 19 improve in execution, 16 worsen and one ties. Identity, stride and shuffled all have fewer total retired direction errors than code here.

## Locating the difference

[Per-PC measurements](losses.csv) cover all 3,021 program and retired conditional PC pairs. Relative to identity, code adds 5,667 errors across 355 pairs and removes 1,891 across 324, a net increase of **3,776**. The two largest increases occur at isqrt byte PCs 6060 and 6072, adding 2,225 and 314 respectively. The whole program adds 2,549. Other changes include +201 at huffbench 7440, +185 at sudoku 7500, +137 at powerwindow 12412 and −121 at dijkstra 6284. These are retired instruction addresses. Joining these observations to a packet by multiplying its fetch address by two would be unwarranted.

In isqrt only 343 of 140,409 update records are in the family. Its family projected floor is one under every map. On all tails its projected floor falls from 10,180 to 2,801 with code. The isqrt execution result therefore tests the limits of generalizing the restricted guarantee.

## Sequential replay of a single bank

The [driver](churn.py) and [independent C++ replay](churn.cpp) process the same identity updates in recorded order for every map. Each program starts empty. At each record the base prediction comes from a two-bit saturating counter indexed by the low 12 bits of the halfword fetch address, initially strongly not taken. All stores predict before the current outcome is revealed, use that base when absent and update immediately on every record. A new entry stores the outcome and initializes a two-bit counter weakly toward it. On hits, a last-outcome rule and a saturating two-bit rule run separately. The base trains on every record.

* Direct has 256 rows and a nine-bit tag. A tag miss replaces the row. Unlimited retains a separate entry for every native index and tag pair. Exact retains a separate entry for every observed address and projected 32-bit word.
* Direct misses equal distinct native keys plus conflict misses. A conflict miss revisits a previously seen index and tag pair after displacement. Replacements include first appearances mapped to occupied rows. Alias hits count direct hits where the full address or projected word differs from the last update to the row. The two-bit disagreement count compares direct with unlimited predictions before training.
* Native cold errors count fallback mistakes on first appearances of native keys. Conflict fallback errors count mistakes on displaced keys. Subtracting both from direct errors leaves errors on hits. Projected cold errors count first-appearance mistakes for the exact store. The capacity columns subtract unlimited errors from direct errors. They can be negative because falling back or resetting the counter can help.

| Map | Native keys | Direct misses | Conflict misses | Direct 2-bit errors | Unlimited 2-bit errors | Exact 2-bit errors |
|---|---:|---:|---:|---:|---:|---:|
| Identity | 186,109 | 1,736,903 | 1,550,794 | 234,834 | 120,279 | 107,170 |
| Stride | 248,325 | 1,772,105 | 1,523,780 | 244,194 | 116,533 | 97,730 |
| Code | 322,359 | 1,900,500 | 1,578,141 | 244,284 | 121,224 | 91,723 |
| Shuffled | 323,076 | 1,892,730 | 1,569,654 | 241,956 | 119,196 | 91,388 |

The [replay](churn.csv) rules out a simple explanation based only on extra displacements **within this proxy**. Code adds 163,597 direct misses relative to identity. First appearances account for 136,250, leaving 27,347 extra conflict misses. The direct two-bit error change of +9,450 splits into +19,939 on first appearances, +14,986 on conflicts and −25,475 on hits. The last-outcome direct difference is +2,848, while unlimited last-outcome errors decrease by 10,852. Model choices matter.

In isqrt distinct native keys rise from 20,143 to 42,960 and direct hits fall from 16,831 to 1,161. Conflict misses **decrease** from 103,435 to 96,288. The direct two-bit change of +2,748 splits into +4,534 first-appearance errors, −1,261 conflict errors and −525 hit errors. Keeping all native keys still gives +7,704, and keeping all exact projected keys gives +2,719. In the latter case +4,840 first-appearance errors outweigh 2,121 fewer repeat errors. This is consistent with less reuse when finer distinctions must be learned online. For the other 44 programs together, the direct two-bit difference is +6,702 while unlimited improves by 6,759. The direct change has the same strict sign as the executed change on 26 programs, the opposite sign on 17 and at least one tie on two.

These are controlled comparisons of simplified predictors on one observed stream. They omit the native bank selector, other histories, usefulness, conditional allocation, speculative effects, update timing and feedback from changed predictions. The numbers cannot identify a causal contribution to SoomRV errors or a cycle effect. Omitting isqrt is a retrospective sensitivity check.

## Reproduction

From this directory with Python 3.10 or newer, a C++17 compiler selected by `CXX` (default `c++`) and the checked-in archives, run the following with assertions enabled. The replay compiles in a temporary directory. The agreement and replay checks read the verified incidence CSV.

```sh
set -eo pipefail
python3 -B proof.py | cmp - proof.csv
python3 -B check.py | cmp - incidence.csv
python3 -B check.py --sites | cmp - losses.csv
python3 -B agreement.py | cmp - agreement.csv
python3 -B churn.py | cmp - churn.csv
```
