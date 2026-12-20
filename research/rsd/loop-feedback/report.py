"""Summarize matched timing and independent loop delay changes from archived counts."""
from pathlib import Path
import csv
import lzma

HERE=Path(__file__).resolve().parent
with (HERE/'inputs.csv').open() as stream:
    meta={r['program']:r for r in csv.DictReader(stream)}
with lzma.open(HERE/'counts.csv.xz','rt') as stream:
    rows=list(csv.DictReader(stream))
with (HERE/'delays.csv').open() as stream:
    delays=list(csv.DictReader(stream))
DELAY=('0','4','8','12','16','24')


def group(source,m,l,fb='0',cohort=None):
    selected=[r for r in rows if r['source']==source and r['main']==m and r['loop']==l and
              r['main_bypass']=='0' and r['loop_bypass']==fb and
              (cohort is None or meta[r['program']]['group']==cohort)]
    assert len(selected)=={'rvdev':18,'rvnew':8,'pair-b':1,None:11}[cohort]
    sums={k:sum(int(r[k]) for r in selected) for k in list(selected[0])[7:]}
    sums['guard']=sums['adj_raw']+sums['pending_saved_raw']-sums['pending_cost_raw']
    sums['programs']=len(selected)
    diff=[int(r['adj_raw'])-int(r['phase']) for r in selected]
    sums['loop_wins']=sum(d<0 for d in diff)
    sums['ties']=sum(d==0 for d in diff)
    sums['phase_wins']=sum(d>0 for d in diff)
    return sums


def table(source,cohort=None):
    print('Source',source,cohort or 'first eleven')
    print('main raw phase small_raw loop_immediate loop_matched loop_same_edge pending_guard loop_phase_matched'
          ' used busy costs costs_busy loop_wins/ties/phase_wins')
    for m in DELAY if source=='fixed' else ('prefix','observed'):
        selected=group(source,m,m,'0',cohort)
        instant=group(source,m,'0','0',cohort)
        forwarded=group(source,m,m,'0' if m=='0' else '1',cohort)
        print(m,selected['raw'],selected['phase'],selected['small_raw'],instant['adj_raw'],selected['adj_raw'],
              forwarded['adj_raw'],selected['guard'],selected['adj_phase'],selected['used'],
              selected['pending_overrides'],selected['cost_raw'],selected['pending_cost_raw'],
              '/'.join(str(selected[k]) for k in ('loop_wins','ties','phase_wins')))
    if source=='fixed':
        print('Reduced raw + loop errors by main delay (rows) and loop delay (columns)')
        print('main',*DELAY)
        for m in DELAY:
            print(m,*(group(source,m,l,'0',cohort)['adj_raw'] for l in DELAY))
    else:
        for order in ('prefix','observed'):
            data=[r for r in delays if r['source']==source and r['delay']==order and r['bypass']=='0']
            assert len(data)==11
            def total(k):
                return sum(int(r[k]) for r in data)
            print(order,'branches',total('conditional'),'mean cycles',round(total('sum_cycles')/total('conditional'),3),
                  'previous same PC pending',total('pending_pc'),'one',total('pending_one'),
                  'two or more',total('pending_multi'),'maximum',max(int(r['max_pc']) for r in data),
                  'earlier instances per branch',round(total('sum_pc')/total('conditional'),3),
                  'adjacent reversals',total('adjacent_decrease'))
    print()


for cohort in ('rvdev','rvnew','pair-b'):
    table('fixed',cohort)
for source in ('hybrid','global'):
    table(source)
print('Eight newer programs at main delay 16')
print('program phase immediate_loop matched_loop same_edge_loop guarded_loop')
for p,ref in meta.items():
    if ref['group']!='rvnew':
        continue
    d={(r['loop'],r['loop_bypass']):r for r in rows if r['main']=='16' and r['main_bypass']=='0' and r['program']==p}
    r=d['16','0']
    print(p,r['phase'],d['0','0']['adj_raw'],r['adj_raw'],d['16','1']['adj_raw'],
          int(r['adj_raw'])+int(r['pending_saved_raw'])-int(r['pending_cost_raw']))
