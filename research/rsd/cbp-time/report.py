"""Recompute the small timing comparison from the retained result rows."""
import csv
from pathlib import Path
import sys
from statistics import geometric_mean
from run import GROUPS

path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('results.csv')
with path.open() as stream:
    rows=list(csv.DictReader(stream))
index={(r['program'],int(r['mode'])):r for r in rows}
assert len(rows)==len(index)==len(GROUPS)*3


def value(group,mode,col):
    return int(index[group,mode][col])


def show(group,mode):
    return f"{value(group,mode,'cycles'):,} / {value(group,mode,'misses'):,}"


print('| Prefix | Raw 30 | Phase | No age | Age keys |')
print('|---|---:|---:|---:|---:|')
for group in GROUPS:
    print(f"| {group} | {show(group,30)} | {show(group,31)} | {show(group,32)} | {value(group,31,'age_active'):,} |")
print()
for mode in (30,31,32):
    misses=sum(value(g,mode,'misses') for g in GROUPS)
    cycles=sum(value(g,mode,'cycles') for g in GROUPS)
    print(f"Mode {mode} totals {cycles:,} cycles and {misses:,} misses ({misses/12000:.5f} MPKI)")
for candidate,base in ((31,30),(31,32),(32,30)):
    ratios=[value(g,candidate,'cycles')/value(g,base,'cycles') for g in GROUPS]
    leave_one=[geometric_mean(ratios[:i]+ratios[i+1:]) for i in range(len(GROUPS))]
    errors=sum(value(g,candidate,'misses')-value(g,base,'misses') for g in GROUPS)
    field='errors_on_age' if base==32 else 'errors_on_changed'
    baseline='errors_on_age' if base==32 else 'raw_errors_on_changed'
    at_change=sum(value(g,candidate,field)-value(g,base if base==32 else candidate,baseline) for g in GROUPS)
    print(f"{candidate} vs {base} geomean {100*(geometric_mean(ratios)-1):+.5f}% cycles,"
          f" {sum(y<1 for y in ratios)}/{sum(y==1 for y in ratios)}/{sum(y>1 for y in ratios)} wins/ties/losses,"
          f" leave-one-out {100*(min(leave_one)-1):+.5f}% to {100*(max(leave_one)-1):+.5f}%,"
          f" errors {errors:+,} ({at_change:+,} on changed keys and {errors-at_change:+,} on equal keys)")
for key in ('full_conditional','conditional','age_active','changed_vs_raw'):
    print(key,sum(value(g,31,key) for g in GROUPS))
for key in ('pending','peak','min_delay','max_delay','reversals','same_cycle_after_write','tail_cycles'):
    values=[int(r[key]) for r in rows]
    print(key,min(values),max(values))
