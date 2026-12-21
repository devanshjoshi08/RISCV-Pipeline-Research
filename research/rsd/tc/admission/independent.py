"""Recompute paired whole-program transfer comparisons without the project scorers.

Run with no arguments for the two archived CSVs, or pass a scratch directory.
--partial skips missing scratch summaries only. Each available file must be complete.
--details adds individual programs and all eight single-program omissions.

Deltas are candidate minus control. A negative cycle change favors the candidate.
For equal program weights, r is the geometric mean of candidate/control cycles.
For pooled results, r is the ratio of cycle sums. A *uniform* candidate clock
period ratio of 1/r would tie elapsed time under the corresponding weighting.
break_even_period_pct is 100*(1/r - 1), negative if a shorter period is required.
The corresponding frequency change at equality is the cycle change in percent.
No measured timing or speedup is inferred. MPKI uses retired instructions.
"""
import argparse
import csv
import sys
from decimal import Decimal as D, localcontext
from itertools import product
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = ('ct', 'cl', 'lp')
POLICIES = ('ordinary', 'exit', 'back')
MODES = ('30', '38')
SETUP = {'adpcm_dec', 'h264_dec'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records(path):
    with path.open(newline='') as f:
        reader = csv.DictReader(f, strict=True)
        require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
                f'{path} has a missing or repeated header')
        for row in reader:
            require(None not in row and None not in row.values(), f'{path} line {reader.line_num}')
            yield row


def sources(root):
    if root is None:
        yield HERE / 'transfer.csv', ('ordinary', 'exit'), MODES
        yield HERE / 'transfer_back.csv', ('back', 'ordinary'), MODES
    else:
        yield root / 'train_0_transfer/summary.csv', ('ordinary',), MODES
        for prefix, policy in [('train', 'exit'), ('fallback', 'back')]:
            for mode in MODES:
                yield root / f'{prefix}_{mode}_transfer/summary.csv', (policy,), (mode,)


def load(root, partial):
    refs = list(records(HERE.parent / 'transfer/branches.csv'))
    ref = {r['program']: r for r in refs}
    require(len(ref) == len(refs) == 8 and SETUP <= ref.keys(), 'bad transfer reference')
    require(sum(int(r['instructions']) for r in refs) == 5624806 and
            sum(int(r['conditional']) for r in refs) == 989316, 'reference totals changed')
    results = {}
    for path, policies, modes in sources(root):
        if partial and not path.exists():
            print(f'Incomplete run, skipping {path}', file=sys.stderr)
            continue
        seen = set()
        for r in records(path):
            p, model, mode = (r[k] for k in ('program', 'model', 'mode'))
            policy = r['policy'] if root is None else policies[0]
            key = (policy, mode, model, p)
            msg = f'{path} {key}'
            require(p in ref and model in MODELS and mode in modes and policy in policies, msg)
            require(key not in seen and r.get('policy', policy) == policy, f'duplicate or mislabeled {msg}')
            seen.add(key)
            b = ref[p]
            require(all(r[k] == b[k] for k in ('sha256', 'instructions', 'conditional')), msg)
            require(int(r['jumps_before_goal']) == int(b['jal_before_goal']) + int(b['jalr_before_goal']), msg)
            require(all(int(r[k]) == 0 for k in ('sweep', 'unmatched', 'overflow')), msg)
            require(int(r['accepted']) == int(r['serviced']) + int(r['pending']) and
                    int(r['writes']) == int(r['serviced']), msg)
            result = (int(r['cycles']), int(r['direction_miss']), int(r['instructions']))
            require(result[0] > 0 and 0 <= result[1] <= int(b['conditional']), msg)
            # If both archives include the ordinary reference, reconcile those pairs.
            if key in results:
                require(policy == 'ordinary' and result == results[key], f'conflicting rows {msg}')
            results[key] = result
        expected = set(product(policies, modes, MODELS, ref))
        if policies == ('back', 'ordinary') and not any(k[0] == 'ordinary' for k in seen):
            expected = {k for k in expected if k[0] == 'back'}
        require(seen == expected, f'{path} incomplete grid, missing {sorted(expected - seen)}')
    expected = set(product(POLICIES, MODES, MODELS, ref))
    require(partial or results.keys() == expected, 'incomplete transfer grid')
    require(results, 'no complete summaries')
    return tuple(sorted(ref)), results


def metrics(pairs):
    n = len(pairs)
    candidate, control = zip(*pairs)
    a, ma, ins = zip(*candidate)
    b, mb, _ = zip(*control)
    ratio = (D(prod(a)) / prod(b)) ** (D(1) / n)
    pooled = D(sum(a)) / sum(b)
    dm = sum(ma) - sum(mb)
    return dict(
        programs=n, wins=sum(x < y for x, y in zip(a, b)), ties=sum(x == y for x, y in zip(a, b)),
        losses=sum(x > y for x, y in zip(a, b)), candidate_cycles=sum(a), control_cycles=sum(b),
        delta_cycles=sum(a) - sum(b), geo_cycles_pct=100*(ratio - 1),
        pooled_cycles_pct=100*(pooled - 1), geo_break_even_period_pct=100*(1/ratio - 1),
        pooled_break_even_period_pct=100*(1/pooled - 1), delta_direction_misses=dm,
        mean_delta_mpki=sum(D(1000*(x-y))/i for x, y, i in zip(ma, mb, ins))/n,
        pooled_delta_mpki=D(1000*dm)/sum(ins))


def comparisons(names, results, details):
    for model, policy in product(MODELS, POLICIES):
        contrasts = [((policy, '38'), (policy, '30'))]
        if policy != 'ordinary':
            contrasts.extend(((policy, m), ('ordinary', '30')) for m in MODES)
        for a, b in contrasts:
            if any((*arm, model, names[0]) not in results for arm in (a, b)):
                continue  # Partial scratch run, available files already validated.
            pairs = {p: (results[(*a, model, p)], results[(*b, model, p)]) for p in names}
            def report(label, group):
                row = dict(model=model, candidate=''.join(a), control=''.join(b), group=label)
                row.update(metrics([pairs[p] for p in group]))
                if len(group) > 1:
                    omitted = {p: metrics([pairs[q] for q in group if p != q]) for p in group}
                    for metric in ('geo_cycles_pct', 'pooled_cycles_pct', 'delta_direction_misses'):
                        values = {p: r[metric] for p, r in omitted.items()}
                        row['omit_min_' + metric] = min(values.values())
                        row['omit_max_' + metric] = max(values.values())
                    row['min_geo_without'] = min(omitted, key=lambda p: omitted[p]['geo_cycles_pct'])
                    row['max_geo_without'] = max(omitted, key=lambda p: omitted[p]['geo_cycles_pct'])
                return {k: f'{v:.8f}' if isinstance(v, D) else v for k, v in row.items()}
            yield report('all', names)
            yield report('without_h264_and_adpcm', [p for p in names if p not in SETUP])
            if details:
                for p in names:
                    yield report('without_' + p, [q for q in names if p != q])
                    yield report('only_' + p, [p])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scratch', type=Path, nargs='?')
    ap.add_argument('--partial', action='store_true')
    ap.add_argument('--details', action='store_true')
    args = ap.parse_args()
    if args.partial and args.scratch is None:
        ap.error('--partial requires a scratch directory')
    names, results = load(args.scratch, args.partial)
    with localcontext() as ctx:
        ctx.prec = 80
        rows = list(comparisons(names, results, args.details))
    require(rows, 'no complete pairs available')
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
