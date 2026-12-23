import re
from collections import Counter
counts=Counter();key=None
for line in open('temp/m5gap.s'):
 m=re.search(r'void loop<(true|false), (\d+), (\d+)>',line)
 if m:key=(m[1],int(m[2]),int(m[3]));span=0
 if not key:continue
 f=line.split()
 if len(f)<2:continue
 if f[1]=='ldapr':start=int(f[0],16)
 if f[1]=='stlr':counts[key[0],(int(f[0],16)-start)//4-key[1]-key[2]]+=1
 if key[1:]==(96,128)and f[1]in ('stlr','ldapr','sub','mov','add')and '#0x1'not in line:print(key,line.rstrip())
 if f[1]=='ret':key=None
print(counts)
assert counts=={('true',8):408,('false',8):408}
