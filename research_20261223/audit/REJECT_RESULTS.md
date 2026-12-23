# Successive-sampling sparse rejection audit

See REJECT_PROTOCOL.md for the proof and grammar, REJECT_EXTENSION.md for the post-screen controls, and REJECT_CPU.md plus REJECT_CPU_PAD.md for the host timing tests. No novelty or general speed claim. Prior work includes [successive sampling with recursive rejection](https://arxiv.org/pdf/2502.18779) and [tree traversal verification](https://openreview.net/pdf/afdb0d99bd3a7953279640aac7152152aaffab70.pdf). The candidate idea is to prove a subtree impossible before its target projection using sparse observations. Verification and sampling remain exact under the stated real-arithmetic model. On this host all executed decisions match the dense implementation. Outward dot envelopes assume ordinary FP32 reductions. The double exponential and recurrence cushions are numerical controls and have no formal libm proof.

## Reproduction

From audit/ on macOS arm64, keep the shared Smol and Qwen model inputs archived by out_results.sha256. All new generated files stay under audit/. Runs use one Accelerate thread.

```sh
python3 -B reject_exact.py > reject_exact.csv
for w in 2 4; do
    python3 -B reject_make.py "$w" > reject_make"$w".csv 2> reject_make"$w".log
    sh run_reject.sh "$w"
    python3 -B reject_score.py "$w" > reject_"$w"_summary.csv
done
sh run_more.sh
python3 -B reject_more_score.py > reject_more_summary.csv
sh run_shape.sh
sh run_cpu.sh
python3 -B reject_cpu_score.py > reject_cpu_summary.csv
```

The generator adapts a private copy of the shared model implementation for genuine sequential proposals without replacement, sampling from the full softmax of a hidden state five layers early or one layer early. Draft and target share the output matrix. Frozen keys are distinct for proposing, testing acceptance, and sampling the fallback or bonus. Binary depth five uses 63 nodes and width four depth three uses 85. Input contexts, model weights and CPU are shared dependencies. Sixteen requests per panel are eight synthetic prompts at lengths 12 and 24, and 16 acceptance draws reuse each tree. These are repeated measurements, not independent model or prompt samples.

Each .tree is identical in layout to frontier's target-state archives. Each .draft row has an unsigned 64-bit FNV diagnostic of raw FP32 logits, then D raw FP32 hidden coordinates. Digest is zero for leaves. Reprojection checks all logit digests and sampled child identities. Each .meta begins with seven packed little-endian signed 32-bit values (16,nodes,D,V,width,parent count,16). For each request and internal parent, two 32-bit counts delimit all deduplicated witnesses and those through the context. Each witness is a packed 32-bit token ID and double unnormalized q. Then come double Q[width] and double u[16][width]. Order is offered children, visible context and retained draft top 32, without duplicates. Separate *_paths.csv records the actual target sequence including the residual fallback or leaf bonus.

## Controls

Independent exact rational enumeration in reject_exact.py covers 54,648 proposed paths and 2,232 full marginal cases across small alphabets. It includes zero target and draft weights, 12,181 threshold ties and 13,904 nonfirst acceptance events. Real-model reference computation separately normalizes the complete target and removes the current normalized draft from its positive residual on each rejection. It cross-checks the λ formula but does not depend on it for decisions. Every reference path was retained. Rich upper scoring uses independently ordered SDOT and the two-γ dot envelope described in TREE_RESULTS.md. Exact sparse control uses observed target rows without uncertainty. Conditional floors and the cheap grouped alternatives are isolated below.

| Projected rows pooled over 1,024 request-draw pairs | Width 2 | Width 4 |
| --- | ---: | ---: |
| Full tree | 64,512 | 87,040 |
| Actual required | 2,470 | 2,331 |
| First proposed child and necessary replay | 6,958 | 4,880 |
| Sibling conditional ratio floor only | 18,026 | 15,863 |
| Sibling sparse λ, no rejection floor | 34,104 | 32,337 |
| Sibling sparse λ with conditional floor | 13,248 | 11,150 |
| Plus known context | 5,883 | 6,411 |
| Rich initial mass and conditional floor | 4,576 | 6,477 |
| Rich grouped conditional update | 3,829 | 4,862 |
| Rich unconditioned sparse λ | 4,310 | 5,141 |
| Rich conditional sparse λ | 3,710 | 4,187 |
| Rich with exact observed logits | 3,591 | 4,067 |
| Rich first feasible child and necessary replay | 2,823 | 2,692 |

Unconditioned means hypothetical removal of all earlier proposals with no extra information from the fact that they must have been rejected for this candidate to be visited. Rich includes context and the top 32 draft IDs known from proposal time. Initial mass uses L1 only, then the conditional floors. The grouped update uses max(L, Σremaining observed e_lo/Q) without retaining individual auxiliary q values. It comes close in width two. Sparse first-feasible replay needs 1,042 and 1,061 passes versus one-pass projection's 1,024 each. It is a strong competing design. First-child-order replay takes 1,255 and 1,390 passes. Thus actual nonfirst choices number 231 and 366. Full leaf bonuses number 179 and 339 respectively, as recorded by the summary CSV. In width two, the conditional increment over rich unconditioned is zero on Qwen early, and mostly concentrated on later exits.

## Host timing gate

The first numerical preflight aborted on a row mismatch. The isolated shape test identifies one-row SGEMM as the changed reduction. Every measured CPU mode now pads singleton groups to two rows and charges the dummy work. Full target projection uses an 8192-column chunk. A separate preflight checks all projected row digests against canonical 1024-column dense output. Runtime includes staged sparse scoring only for active parents, compacting, all target projection sweeps, and the same full double residual sampler with stored draft probabilities. It excludes generating proposals, prior layers and storing or transporting q. It does not measure whole-system speed. See reject_cpu_summary.csv for matched groups on the two late-exit panels, fixed verification draw zero, two paired order rotations, B1 and B4. The four groups in B4 contain distinct prompts at equal prefix length.

Dense time divided by conditional time spans 1.35–3.17 across the eight cells. First-child replay time divided by conditional spans 1.14–1.66. The stronger comparison to the identical sparse list without the conditional floor spans 0.957–1.071, and first-feasible replay spans 0.966–1.091. The host is shared, order effects remain plausible, and tiny samples do not justify a timing win over these strong controls. Main evidence so far is a mathematical safety condition plus reduced retained work. More definitive tests require comparable prior mechanisms, exact kernels and stronger acceptance panels.
