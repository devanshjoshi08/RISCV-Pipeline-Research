# Multi-wave suffix reuse

23 December 2026, 11:31 UTC. Independent exact rational challenge of the root team's backward block rule. This is a finite mathematical test with synthetic autoregressive distributions. No hardware or model performance is inferred.

## Protocol

Run in this directory with Python 3.10+ and assertions on.

```sh
python3 verify.py > example.txt
python3 sweep.py --shift > shift.txt
python3 sweep.py > tests.csv
```

A visible history records every prior accepted count and emitted string. Hidden old trajectory and retained kernels stay latent. Enumerate all initial drafts, every outcome of the backward sampler and all refill paths through length L. At each wave also check local output and prefix atoms from the scaled positive part and complete the local outputs with the true target distribution to test every visible history. Compare final string law to explicit autoregressive multiplication. New tail uses Q given emitted plus retained prefix. A bonus, where enabled, comes from P after a full accept. Fraction arithmetic throughout all comparisons. Prefix metrics benchmark integrating out all hidden kernels conditional on the visible history. A verifier with that information has strictly more knowledge.

* recycle applies both coins, retaining partner on a failed second coin or x on a failed first, with row labels from P evaluated on the old proposal prefix.
* redraft uses conventional block verification and redraws the entire remaining draft from Q each pass.
* standard adds blind raw suffix reuse to the conventional verifier with original q labels. blind uses the new verifier coins but discards all changes to the suffix.
* rebased keeps the new draws but labels them using P on the corrected trajectory. Tested only with full support.

## Exact checks

The 729 exhaustive models cover all six binary depth-two rows with probability in {0, 1/2, 1}. Remaining cases use seed 78532347, random categorical integer weights with zeros permitted in sparse cases, and designated equal-row or equal-model cases. Totals include repeated and easy models. L up to six, K up to four, at most three categories.

| Mode | Models | Histories | Failures of causal balance | Models with wrong string law |
| --- | ---: | ---: | ---: | ---: |
| recycle | 1833 | 11837 | 0 | 0 |
| redraft | 1833 | 11325 | 0 | 0 |
| standard | 1833 | 10988 | 4064 | 798 |
| blind | 1833 | 10984 | 4017 | 796 |
| rebased | 528 | 4018 | 1490 | 440 |

Recycling checked 47118 states. In 1490 of 6552 histories with retained tokens, conditioning on the complete proposal kernel vector gives an invalid proposal law for at least one row. This full-vector test includes cases where ordinary fresh autoregressive future rows encode earlier proposals. Causal balance uses only x before the row and kernels up to and including it. Causal balance held at every history. Against exact marginal proposal BV, 663 histories in 248 models had strictly lower expected local acceptance. Gaps for invalid controls have no meaningful interpretation.

## Mechanism

Let z be incoming carry, with p and q current kernels. Integrating the future, reaching the row with token v has measure [q(v)−zp(v)]₊. The first coin removes [q(v)−p(v)]₊, transferring it to partners with law proportional to [p−q]₊. The second emits [zp(v)−q(v)]₊. Remaining mass for token v is therefore

    [q(v)−zp(v)]₊ − [q(v)−p(v)]₊ + [p(v)−q(v)]₊ − [zp(v)−q(v)]₊ = (1−z)p(v).

Hence on continuing backwards the retained value has row law p after integrating over the replaced draft token. The old kernel p is known given the old earlier path. Earlier backward decisions depend on that earlier path and independent coins, so conditioning on those decisions and retained earlier tokens preserves p. Future row labels can disclose the old token and must stay unconditioned. In a new wave one can represent causal proposal kernels as a random autoregressive tree, sampling the label at each node using its conditional law given the ancestral labels and token path. Unvisited subtrees can be sampled independently. Per-tree ordinary BV mass identities give local output and prefix laws after averaging. This establishes no optimality against verifiers that know the marginal draft tree. Selection or pruning using hidden future labels requires separate justification.

## Strict loss

[Small positive-support witness](example.txt), probabilities of token zero. P(root)=3/4, P(0)=P(1)=1/2, P(00)=P(10)=3/4, P(01)=5/8, P(11)=1/4. Q(root)=1/4, Q(1)=3/4, all other rows 1/2. First correction to 0 has mass 1/2. Given this event the retained suffix distribution exactly matches the two-row target. Local whole-suffix pass probability is 29/32 while exact marginal BV gets one. Blind reuse gives output TV 5/96.

[Shift family](shift.txt). Q forces root 1, P forces 0. Q afterward is iid uniform on A symbols. P at position two is deterministically 0, then copies the preceding token on the old root and is uniform on the new root. Carry vanishes after the first mismatch. The retained suffix becomes (0,x₂,…,x_{K−1}), a perfect marginal sample from the new target, with kernels point masses on each retained value. Local pass probability through t retained rows is A^(1−t), giving at most 1+1/(A−1) expected pass length versus K−1. Softening each spike by 0.001 per alternate symbol keeps the binary K=6 whole-suffix discrepancy at 0.064375 versus 0.99750911. These measure pass length at a specified history. They do not directly give generation throughput.
