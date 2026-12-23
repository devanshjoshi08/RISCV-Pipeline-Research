#!/usr/bin/env python3
from run import cases,base
from collections import Counter
import csv,sys,lzma,struct
def view(f,name):
    with lzma.open(f,'rb') as z:data=z.read(64*1000000)
    ids={int(r['id']):r['name'] for r in csv.DictReader(open(base/'gpr.csv'))}
    hits=Counter();at={};prev=None
    for j,(ip,b,t,D,S,wr,rd) in enumerate(struct.iter_unpack('<QBB2s4sQ8xQ24x',data)):
        if prev and ip-prev[0] in [2,3] and j>=150001:
            hits[prev]+=1;at.setdefault(prev,j-1)
        x=S[0]
        prev=(ip,ids[x]) if x in ids and x in D and 25 in D and not b and not S[1] and not wr and not rd else None
    print(name,[(hex(pc),r,c) for (pc,r),c in hits.most_common(10)])
    if len(sys.argv)==2 and hits:
        start=at[hits.most_common()[0][0]]-8
        for j,(ip,b,t,D,S,wr,rd) in enumerate(struct.iter_unpack('<QBB2s4sQ8xQ24x',data[start*64:(start+55)*64]),start):
            label=lambda a:'+'.join(str(ids.get(x,x)) for x in a if x)
            print(j,hex(ip),label(D),'←',label(S),f'B{t}' if b else hex(rd) if rd else 'W'+hex(wr) if wr else '')
for f,name in cases('spec17'):
    if name in sys.argv[1:]:view(f,name)
