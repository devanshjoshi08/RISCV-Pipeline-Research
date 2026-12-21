# All-load address forecast census

This check reads each corrected seven-word timing record directly. It uses no launch code, branch labels, register-dependency graph or cone model. The first 400,000 architectural instructions populate history only. Every load piece after that counts, including every piece of a multi-piece instruction. Windows start from empty histories.

For the current per-PC load ordinal n, search backwards to the latest ordinal j with issue + 1 strictly before fetch. Reuse forecasts the line at j. Stride additionally requires j − 1 available, then adds the unsigned byte difference times n − j to the byte address at j modulo 2^64. Stable requires j − 2 available and the two differences equal. All matches use only the addressed 64-byte line. The union sends one request per distinct forecast line per piece, so a load has at most two requests and one match. The oracle always requests the actual line once.

| Corrected cohort | Load pieces | Multi-piece loads counted by piece | Last requests / matches | Stride requests / matches | Stable requests / matches | Union requests / matches |
|---|---:|---:|---:|---:|---:|---:|
| Pilot | 5,540,272 | 1,393,579 | 5,531,651 / 3,565,214 | 5,515,421 / 3,519,126 | 3,105,748 / 2,615,770 | 7,466,290 / 3,938,529 |
| Reserved | 3,141,112 | 1,015,384 | 3,135,031 / 1,829,974 | 3,130,332 / 1,757,608 | 1,348,693 / 1,168,977 | 4,284,025 / 2,051,096 |

[census.csv](census.csv) gives all windows. The h_ columns count matches. The two forecasts coincide on 3,580,782 pilot and 1,981,338 reserved requests. On 3,161,797 pilot and 1,545,025 reserved loads at least one intervening observation is unavailable between j and n. All-line accuracy alone cannot establish launch timeliness, bandwidth feasibility or branch savings.

## Checks

Run in this directory using Python 3 with assertions enabled.

```sh
python3 -B verify.py
python3 -B gather.py /tmp/tc-slices.EDxG2BWK
```

The first command reproduces the census from [states.csv](states.csv) and checks every all-load request and match count against [results.csv](../launch/results.csv) and [summary.csv](../launch/summary.csv). All 90 window rows and 70 aggregate rows agree exactly. The optional second one requires C++17 and the original timing files. It checks each file's byte count and SHA-256 against its cohort runs.csv, regenerates the joint counts in a temporary build and compares all 18 windows.

In states.csv, flags bits 0 through 10 denote a multi-piece load, nonfinal load at architectural instruction 400001, immediate prior observation ready exactly at fetch, last forecast exists, last hit, intervening gap, stride exists, stride hit, duplicate line, stable stride, and missing readiness of j − 1 when it exists. These counts preserve overlaps such as hits where both proposals coincide.
