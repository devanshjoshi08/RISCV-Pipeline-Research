"""Exact one-word bank constraints for a fixed circular access set.
Includes all possible placements, not just modulo-indexed placements."""
from nets import NG,S
import csv,sys
def misses(n,s):
    return set(range(n))-{(x-y)%n for x in s for y in s}
def audit(label,n,s,drop):
    s=set(s) - ({0} if drop else set())
    m=n//2
    hole=misses(n,s)
    # If three words could share one port, translate one word to zero.
    # Then the remaining two offsets and their difference must be holes.
    assert m in hole and not any((x-y)%n in hole for x in hole for y in hole)
    both=s|{(x+1)%n for x in s}
    assert not misses(n,both)
    # Independent direct enumeration of simultaneous physical words.
    unseen=set(range(1,n))
    for g in range(n):
        touched={(g-i)%n for i in s}
        assert len({x%m for x in touched})==len(s)
        if 0 in touched:unseen-=touched
    assert unseen==hole
    # Anchors must preserve any sequence of live groups, even over physical wrap.
    span=17 if label=='NG' else 10
    size=n//(n//span)+(1 if n%(n//span) else 0)
    bands=n//span
    # Repeated complete bands of size span or greater, assign local position as color.
    color=[]
    for i in range(bands):color.extend(range(n//bands+(i<n%bands)))
    assert len(color)==n and max(color)==size-1
    for i in range(n):
        assert len({color[(i-j)%n] for j in range(span)})==span
        if label!='NG':assert len({((i-j)%n)%12 for j in range(span)})==span
    return label,n,drop,len(s),' '.join(map(str,sorted(hole))),m,n,span,size
if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('model words drop0 offsets unpaired_residues banks_1frame banks_adjacent live_groups min_anchor_colors'.split())
    for label,n,s in [('NG',142,NG),('xs0',34,S),('xs2',34,S|{4,5})]:
        for drop in (0,1):w.writerow(audit(label,n,s,drop))
