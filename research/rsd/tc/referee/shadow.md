# Independent check of the shadow runs

**The reversal survives recounting.** The default P12 leader has 283 more retired direction errors than the default raw leader, though P12 predicts better in aggregate on either leader's fixed trajectory. No cycle count can be assigned to a passive observer.

[patch.py](../shadow/patch.py) uses separate compact tables and two 30-bit histories. Both registered lookups precede the same service decision. The leader controls fetch, the shifted speculative bit and redirects for both histories. An observer prediction is saved alongside the conditional BTB-hit flag. It does not choose subsequent events. The [alternative BTB](../shadow/target.py) also allocates on resolved conditional fall-throughs, using the computed target. It changes traffic and replacement. No independent target baseline with that altered BTB and observation disabled is archived.

[shadow.py](shadow.py) parsed all 6,776,764 PAIR records across 44 runs. All score fields reproduce. Each default leader's PC, history, prediction and actual outcome sequence matches its earlier [RTL run](../run/rtlnew.tar.xz). Every run matches the independent PC/outcome digest and architectural state. At each retirement, raw and P12 either match exactly or have the expected short-marker or full-age relation, including the top bit. This verifies consistency of the age field's location. The logs cannot independently reconstruct the full speculative age or all table updates. For the altered BTB, reported write counts equal requests and reported overflows are zero. Taken requests alone do not give the write count of the default runs.

## Accounting for the reversal

Let a,b be raw and P12 errors on the raw-led run, and c,d the same two counts on the P12-led run. Only a and d correspond to the independently steering predictors. There are two orders for going from a to d, through b or through c. Averaging the orders splits d−a into a within-trajectory contrast ((b−a)+(d−c))/2 and a between-trajectory contrast ((c−a)+(d−b))/2.

| BTB | a | b | c | d | Within | Between | Observed | Interaction (d−c)−(b−a) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Default | 59,019 | 58,743 | 59,835 | 59,302 | −404.5 | +687.5 | +283 | −257 |
| Train fall-throughs | 58,498 | 57,707 | 58,583 | 58,495 | −439.5 | +436.5 | −3 | +703 |

The split is arithmetic. Trajectories are themselves chosen by the predictors. The between term combines changes to speculative histories, service opportunities, table training and other feedback. The interaction measures how much the within contrast changes with the leader. The diagonal cycle differences, using geometric means across programs, are +0.254284% and −0.237663%.

[Program results](shadow.txt) show concentration. Removing anagram from the default set gives within-trajectory deltas +322 and −31, with observed +1,006. Removing picohttp from the alternate BTB gives +47 and +769, with observed +699. Removing isqrt from the alternate gives observed −636. These omissions are sensitivities on exposed inputs.

## Where predictions disagree

| BTB | Leader | Unchanged word | Changed marker | Changed age | P12 minus raw |
|---|---|---:|---:|---:|---:|
| Default | Raw | +26 | −302 | 0 | −276 |
| Default | P12 | −106 | −392 | −35 | −533 |
| Train fall-throughs | Raw | +115 | −61 | −845 | −791 |
| Train fall-throughs | P12 | +142 | +625 | −855 | −88 |

Within each trajectory these bins partition observations by the current raw and encoded words. Earlier key changes can affect later table state in every bin. Across leaders, only 1,764 default ordinals differ in conditional-hit status, contributing a net +4 of the +283 observed misses. With fall-through training, 29 ordinals differ, contributing +6 of −3. These counts cannot rule out downstream consequences of earlier BTB changes.

Reproduce from this directory with `python3 -B shadow.py | cmp - shadow.txt`. This check uses the archived outputs and runs no simulations.
