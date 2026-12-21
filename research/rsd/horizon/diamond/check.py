"""Verify the decoder accepts synthetic positives and explain the lack of matches."""
import csv
from collections import Counter
from probe import op,classify,d
add=op(0x00110193)
lw=op(0x00012183)
assert op(0x0080006f)=='j8' and op(0xffdff06f)=='j-4' and op(0x008000ef)=='x'
assert add=='a19_0_0.3' and lw=='l2.3'
for a,b,expected in [(add,add,'pair_alu'),(lw,lw,'pair_load'),(add,lw,'pair_other'),
                     (lw,'l2.4','pair_other'),('l2.0','l2.0','pair_other'),(add,'x','other')]:
    assert classify(12,[a,'j8',b])==expected
assert classify(12,[add,'j12',lw,lw])=='two_longer'
assert classify(8,[add])=='one_alu' and classify(8,[lw])=='one_memory'
counts=Counter()
classes=Counter()
for r in csv.DictReader((d/'shapes.csv').open()):
    off=int(r['offset'])
    classes[r['shape']]+=1
    sig=r['signature'].split()
    if not 12<=off<=24:continue
    j=sig[off//4-2]
    if not j.startswith('j'):continue
    delta=int(j[1:])
    if delta>=24:counts['far']+=1
    elif delta<0:counts['back']+=1
    else:
        counts['near']+=1
        assert (r['program'],r['pc'],r['count'],r['exit'])==('minmea','7504','64','0')
        assert 'x' in sig[:off//4-2]+sig[off//4-1:off//4-2+delta//4]
print('Candidates with fallthrough jump',dict(counts),'all shapes',dict(classes))
assert counts==dict(far=98,back=32,near=1)
assert classes==dict(one_alu=219,one_memory=61,other=4591)
