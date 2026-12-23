import csv,statistics as st,collections
a=list(csv.DictReader(open('series.csv')))
for d in a:
 for k in d:d[k]=float(d[k]) if k=='accepted_overlap' else int(d[k])
assert len(a)==16*6*32
print('policy prod target_calls target_rows w6_calls w6_rows w6_overhang max_wait W6hits/W6 borrow_hits/borrow max_depth corrections')
for p in range(3):
 for mode in range(2):
  g=[r for r in a if r['policy']==p and r['method']==mode]
  assert len(g)==512
  def tally(name):return sum(x[name] for x in g)
  assert tally('bonus')==tally('hit')
  assert tally('round')+tally('bonus')==len(g)
  assert tally('targetrows')==2*tally('round')-tally('terminal')
  borrowed=[r for r in g if r['depth']>0 and not r['terminal']]
  primary=[r for r in g if r['qcall']]
  assert all(bool(r['qcall'])!=bool(r['depth']) for r in g if not r['bonus'] and not r['terminal'])
  def hits(seq):return f"{sum(r['hit'] for r in seq)}/{len(seq)}"
  print(p,mode,tally('round'),tally('targetrows'),tally('qcall'),tally('qrows'),tally('qrows')-tally('qcall'),max(r['qrows'] for r in g),hits(primary),hits(borrowed),max([r['depth'] for r in borrowed] or [0]),sum(r['hamming']!=0 for r in g))
  if borrowed:
   def depth(d):return [r for r in borrowed if min(r['depth'],3)==d]
   for i in range(1,4):
    row=depth(i)
    if row: print('  depth',i,hits(row),'mean',round(st.mean(r['accepted_overlap'] for r in row),4))
