# Integer ticket reuse across repeated verification windows

An independent check of the proposed fused integer block rule. For each row x, let q(x) and p(x) be integer masses with a common total T. A fixed bijection sends tickets (x,u) at the proposal to (y,v) at the target, fixing the first min(q(x),p(x)) ranks. The code uses ascending source and destination residual tickets. In a forward scan store cumulative proposal mass M, surviving mass N, and mixed-radix rank R, initially 1, 1, 0. Update R←R+uM, N←min(Mq(x),Np(x)), M←Mq(x). Accept the entire window when R<N. On rejection process each row from the right using its pre-update M,N. Split R=uM+r, map the local ticket and form D=vM+r−Np(y). Negative D commits the correction at this row. Otherwise defer y and split D=d(M−N)+r′. The new earlier rejected rank is N+r′. When N=M the deferred branch is unreachable.

## Repeated deterministic rank reuse fails

Reusing d as the next private rank for y without additional entropy can bias later outputs. With one binary head, T=2, four rows and width four, use q=(1,1) everywhere. Use p=(0,2) initially and after zero, and p=(1,1) after one. Enumerating all 16 input tapes yields five occurrences of 1011 rather than four, and three of 1101 rather than four. The TV distance is 1/16. Resetting ranks only when a retained label changed worsens TV to 29/256. See reset.txt. First-pass correctness does not imply correctness over repeated windows.

A more subtle failure applies to resetting only deferred rows whose destination has multiple contributing source labels. Let T=3 and width and length five, with q=(1,2) except q(root)=(0,3). Use p=(2,1) except p(1)=p(01)=(1,2) and p(110)=(3,0). The cheaper rule that refreshes only growing masses p(y)>q(y) except the final position yields probabilities 15/243 for 00010 and 5/243 for 01010, against targets 16/243 and 4/243. The multiple-source-only rule also has TV 1/243. The bug is conditioning on old x through a later target law. It can reveal earlier private ranks through the folded residue r′ as well as the local d. See simple.txt, targeted.txt and latent.txt. A favorable screen in stress.txt alone misses this.

## Repairs and limits

1. After a sweep, draw fresh independent ranks uniformly conditional on all retained labels. Proposal labels retain the correct triangular law after earlier slots are integrated. Resetting rank alone at the instant of a later decision may be insufficient if an earlier residue already leaked.
2. With fixed scans, a tail extension using only older labels *before* the last column, and no other use of the terminal old proposal, omit refreshing the terminal slot. Its input ticket can be integrated out completely. Then the bijective image is uniform over all target tickets given the preceding labels and ranks.
3. A cheaper post-wave rule refreshes every deferred rank through the **last ambiguous nonterminal**. For row y deferred at carry N/M, find possible source labels over v≥floor(Np(y)/M). Mark ambiguous if more than one is possible. Traversing backward, a terminal or unique-source row contributes the full D interval [0,(M−N)p(y)) given the preceding columns and the retained y. The resulting d and lower residue are independent uniforms. This induction can stop at the first ambiguity encountered from the right. Refresh it and every earlier deferred rank to prevent leakage of the potentially biased lower rank. This argument assumes fixed positional kernels and decisions, with the terminal old label hidden and no use of private rank or transport details to set later proposal laws. A production implementation would need an efficient ambiguity check for its actual row map.
4. An alternative online repair uniformizes **all of D** before splitting. Conditional on old x, retained y, and a contiguous destination interval v∈[l,h), surviving D is uniform on [max(0,lM−Np(y)),hM−Np(y)). Expand to the entire (M−N)p(y) interval with independent unbiased random bits. Equivalently, if the source interval has size L and the destination K, normalize its index to zero, then append random bits doubling the covered range until L≥K. If the index is below K return it. Otherwise subtract K from index and range and repeat. This may take unbounded iterations. Multiple disjoint intervals need explicit accounting. The exact enumeration integrates the full redraw probabilities and does not time or implement a production random-bit reservoir.

## Controls

The primary script recycler.py enumerates outcomes on 213 finite cases. It checks equal-total autoregressive binary and ternary heads, zero supports, windows of 3–5, outputs of 4–7, two tail rules and targeted failures. Full reset, full except last, prefix reset and whole-D repair all match exact target output probabilities. Mean nontrivial rank redraws per case are respectively 1.504, 0.780 and 0.382 for the first three. Ambiguity-only fails 3 cases. This is a finite challenge set, not an unbiased failure-rate estimate. Different schemes may condition future work differently. Whole-D recurrence differed from post-wave full refresh in expected pass count in seven cases and from an independent Bernoulli formulation in three.

Four rows, three labels and T=2 illustrate pass-count differences. Let q always propose 0 except for a fair draw on {0,1} at row two. Let target row one be fair over {0,1}, row two always 2, row three after (0,x) equal x and after (1,x) equal b, and row four always 0. Ascending ticket transport with post-wave full refresh takes expected 3 passes for b=0 and 5/2 for b=1. The conventional fused Bernoulli kernel takes 11/4 in both cases. All three final laws agree. See count_witness.txt.

Run from this directory with standard Python, without external input. The generated JSONs are retained for exact reproduction. Avoid overwriting them in place when rerunning witness searches.

```sh
python3 -B reset.py
python3 -B bern.py
python3 -B count_witness.py
python3 -B recycler.py
```

probe.py implements the deterministic scan. random_check.py, small.py, latent.py, targeted.py and simplify.py are discovery probes. reset.py uses exact weighted enumeration of retained ranks and new draws. bern.py integrates the stochastic gates separately. recycler.py uses another recursion for complete D refresh. No large multihead proof or hardware speed is implied.
