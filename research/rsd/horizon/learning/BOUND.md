# Post-hoc reachability check

The screened candidate failed. Before computing the ceiling, ask a narrower question. If tagged-provider services may write any value into the low bit, can even the best choice reach the original 1% target? Keep all ID 0 updates mandatory, all signs protected on tagged updates and read and write times fixed. Allow a separate clairvoyant binary decision at every covered service, including those without a regular lookup. This also covers leaving the bit untouched. Score every mode. Preserve the original decision even if headroom exists.

## Exact minimum on a fixed schedule

Use one dynamic program per base row. A particular row's decisions cannot change any other row on the frozen trace. For the most recent service to the row at tick s, let x and z be its physical two-bit values visible to reads at s+1 and s+2, respectively, assuming no new service. Keep the least accumulated cost for each pair (x,z) in the 16-element state space. Start in (0,0). Only the scheduled service times and the fixed reference labels are needed.

For a later tick t, use c = x if t = s+1 and c = z otherwise. Charge each eligible lookup at t one error if its label differs from the high bit of c. Process all reads on this edge before the training event. If a new service occurs at t, the value visible at t+1 is z. For the value v visible at t+2 there are two cases.

- On an ID 0 service set v = c+1 for taken or c−1 for not taken. If this lies outside 0 through 3, set v = z. A saturated operation issues no assignment, so an intervening write survives.
- On any other service allow either v = z AND 2 or v = (z AND 2) + 1. This preserves the physical sign when the low bit is written. One of those choices always leaves the value alone.

Relax (z,v) with the charged cost and set s = t. Future reads, sampled values and transitions depend only on this pair and the schedule. Keeping the cheapest path per pair is exact by induction. Take the minimum at cutoff and sum over rows. A clairvoyant oracle can optimize every covered update including writes whose future benefit would be unknowable to hardware.

[replay.cc](replay.cc) checks the recurrence against explicit enumeration over all six-step provider masks and binary label words under four spacing patterns, with synthetic read costs before each write request and on both trailing edges. The explicit path test uses the separate chronological prediction model. All 16,384 cases and 186,624 paths pass.

## Result

| Routing | Eligible errors under All | Oracle minimum | Maximum saving | Saving required for 1% of regular errors |
|---|---:|---:|---:|---:|
| Exit | 3,243 | 2,659 | 584 | 949 |
| Repeat | 3,977 | 3,699 | 278 | 944 |
| Older | 5,437 | 4,524 | 913 | 945 |
| Tag | 4,586 | 4,518 | 68 | 951 |
| Row | 4,080 | 3,812 | 268 | 946 |

The [per-image scores](bound.csv) can have negative maximum savings. All may reverse the prediction on a covered update, outside the oracle's allowed actions. The primary ceiling is 584 / 94,806 = 0.616%. No covered low-bit policy can attain 1% on this replay. This restriction excludes policies changing full training on ID 0, signs on tagged requests, the lookup schedule, allocation or the provider. It does not bound a live core.
