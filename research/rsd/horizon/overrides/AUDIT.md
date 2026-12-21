# Independent audit of the override screen

## What the two votes mean

I inspected [the patch](run.py), [checks](check.py) and the patched CBP implementation. I found no use of the true outcome to decide the issued override. The [reference interface](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cond_branch_predictor_interface.cc#L54-L103) passes TAGE-SC-L through the sample predictor unchanged. At prediction, the test records the **final** bit F, an override bit O indicating F differs from the TAGE-plus-loop direction after SC arbitration, and a measurement-region bit. They are indexed by sequence number and piece. Disagreement of raw SC with TAGE can be vetoed and never become an override.

The [execution callback](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cond_branch_predictor_interface.cc#L134-L151) re-predicts from the saved history, including the checkpointed loop table and selector, and live TAGE and SC arrays. A recomputation does not overwrite O. The issued bit is checked against the callback. Within the stock eligibility checks, persistent permission means O and issued F correct **and** recomputed final correct and different from recomputed intermediate. Since directions are binary this implies the same pair of direction bits both times. It establishes neither the same provider nor the same SC score. The complement includes cases with a wrong issued final bit as well as no issued reversal. An incremental override bit per in-flight conditional is needed if F already travels with the instruction, two bits otherwise. The scoring bit is instrumentation. The host maps do not establish a hardware budget.

There is a portability hazard. The essential map insertion in the audited patch is inside C++ `assert`. The recorded `-O3` command retains assertions, but `-DNDEBUG` would remove the insertion. Keep assertions active for this artifact.

## What stays coupled

The [reference implementation](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h) receives the actual direction immediately for most history updates and uses the issued prediction to speculate the loop update. It chooses loop repair from the **recomputed** final prediction's correctness. This inherited behavior can change as policies diverge. A positive permission count measures entry into the allocation search. Existing bank, usefulness and strength checks can still prevent installation. The suppression RNG draw is consumed in each arm. Additional allocation draws and shared loop randomness can diverge immediately thereafter. The half and transient comparisons do not match the persistent policy's attempt rate. Their results alone cannot establish that persistence carries useful information beyond increasing attempts.

The 400k warm-up runs the selected policy in each window. Measurement follows prediction ordinal, including eligibility for late updates to measured branches. Each trace has six nonempty epochs of 400k architectural instructions. The calculation excludes epoch zero and includes the final zero-instruction timing tail. [The driver](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/cbp.cc#L298-L329) terminates predictors at EOF before reporting cycles. This does not force all execution notifications. Outstanding checkpoints contribute to issued prediction counts but have yet to receive update-time classification. The two windows in each category are related. Totals weight absolute counts.

[Simulator timing](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L763-L824) uses one conditional direction and perfect indirect prediction here. The penalty formula charges each override independently on top of native cycles. For harmful reversals a real split design could spend the first ticks on the correct path, then redirect incorrectly. Native misprediction recovery is already charged from the initial prediction. Overlap, competing redirects, fetch width, recovery effects, update timing and incorrect-path state can change the result. A fixed penalty is a sensitivity, with no direct interpretation as elapsed cycles recovered. Fix-only and harm-only charges below are stress tests, neither bounds nor simulated timing.

## Independent results

I checked every archived log against the 72 completed simulator outputs in the sc3 workspace. For each of the 12 stock runs, removing **only** the SC line leaves exactly the same text as the prior [unmodified stock log](../../tc/cbp/logs.json.xz), including all epochs, branch counts, cache statistics and cycles. These logs do not expose individual issued bits. Per-event prediction equality cannot be inferred from this test. The older cbp-time prediction binaries use a [different predictor](../../cbp-time/interface.patch). No new traces or simulations were generated for this review.

**The saved bit has little opportunity to distinguish the controls here.** On the stock trajectory 10,891 of 11,024 eligible events (98.79%) already satisfy persistence. On its own trajectory the persistent policy admits 10,043 of 10,179 attempts, including 10,041 classified persistent. The all policy admits 10,103 on a different trajectory. Subtracting those two permission totals does not count decisions caused by the saved bit. A direct matched-state comparison would have to log the alternative admission at each common eligible event along with the draw.

- Measured intermediate mistakes can be recovered exactly as final errors plus fixes minus harms. They decrease by 827 (80,986 to 80,159). Net SC fixes decrease by 590 (6,729 to 6,139). The final error reduction is 237. Intermediate correctness is conditional on the ordinary final predictions driving feedback. This is not a run without SC.
- Issued reversals decrease by only 210 of 21,237 (0.99%). Native cycles rise by 6,587. A linear reversal charge must exceed 31.36 ticks to offset that change. At two ticks the increase is 6,167. Charging fixes alone adds 5,787 and charging harms alone adds 6,967 relative to equally priced stock. These comparisons keep the full timing tail. The 12 stock runs finish with 150 outstanding conditional checkpoints in total, versus 155 for persistent.
- Web alone contributes +8,922 native ticks and +9,040 at two ticks. Dropping both web windows changes the two-tick contrast to −2,873. This descriptive sensitivity does not change the frozen negative decision or justify excluding web.

## Reproduce from the archive

Run the following in this directory with assertions enabled. Each mode line prints scored branch count, overrides, fixes, harms, final errors, eligible events, persistent events, permissions, pending, intermediate errors, measured cycles, tail cycles and three two-tick deltas against stock (all, fixes only, harms only). The per-window rows print deltas in final errors, overrides, native cycles and the primary two-tick cost.

```sh
python3 -B - <<'PY'
import csv, json, lzma, re
from pathlib import Path
from collections import Counter, defaultdict
def load(p):
    return json.loads(lzma.decompress(Path(p).read_bytes()))
stock = load('../../tc/cbp/logs.json.xz')
obs = load('logs.json.xz')
cols = 'mode n ch fix harm wrong eligible stable kept pending'.split()
totals = defaultdict(Counter)
windows = {}
for label, path in [('a','external/reader.csv'),('b','cbp-later/inputs.csv')]:
    for r in csv.DictReader(open('../../'+path)):
        g = r['group']
        if g.startswith('sample_'): continue
        name = label+'_'+g+'_'
        for mode in range(6):
            log = obs[name+str(mode)]
            sc, = re.findall(r'^SC ([0-9 ]+)$',log,re.M)
            c = Counter(dict(zip(cols,map(int,sc.split()))))
            assert c['mode']==mode and c['fix']+c['harm']==c['ch']
            if mode==0:
                assert re.sub(r'^SC .*\n','',log,flags=re.M)==stock[name+'-1']
            ep = [s.split() for s in log.split('EPOCH       Instr')[1].splitlines()[1:8]]
            assert int(ep[0][4])==int(r['warmup_conditional'])
            assert sum(int(t[4]) for t in ep)==int(r['conditional'])
            for idx,key in [(2,'cycles'),(4,'n'),(5,'wrong'),(10,'CycWP')]:
                full = sum(int(t[idx]) for t in ep)
                part = full-int(ep[0][idx])
                if idx in (2,10):
                    assert full==int(re.search(r'^'+key+r'\s*=\s*(\d+)',log,re.M)[1])
                    c[key]=part
                else: assert c[key]==part
            c['tail']=int(ep[-1][2])
            c['middle']=c['wrong']+c['fix']-c['harm']
            totals[mode].update(c)
            windows[name,mode]=c
assert len(obs)==len(windows)==72
for m,a in sorted(totals.items()):
    diff = a.copy()
    diff.subtract(totals[0])
    print(m,*[a[k] for k in cols[1:]],a['middle'],a['cycles'],a['tail'],
          *[diff['cycles']+2*diff[k] for k in ('ch','fix','harm')])
print('paired persistent minus stock')
for g,m in windows:
    if m==1:
        v=windows[g,m].copy()
        v.subtract(windows[g,0])
        print(g, v['wrong'], v['ch'], v['cycles'], v['cycles']+2*v['ch'])
PY
```
