"""Check implicit address equality constraints and repeated index opportunities."""
from ligra_test import *
from collections import Counter
import struct
def main():
    r=next(x for x in csv.DictReader((ROOT/'inputs/Graph_prefix.csv').open())if x['name']==CASE)
    path=ROOT/'scratch/traces/Graph'/r['path'];assert sha(path)==r['sha256']
    with lzma.open(path,'rb')as f:raw=f.read(64*1000000)
    q=Counter();previous=None;assoc={};table=[None]*128
    stack=set();writes=set();prods=set();other=set();interval_writes=0;rsi_writes=0;esi_writes=0
    for n,z in enumerate(struct.iter_unpack('<Q8B6Q',raw)):
        pc=z[0]
        if n<150189:continue
        if 4 in z[3:5]:rsi_writes+=1
        if 47 in z[3:5]:esi_writes+=1
        if z[9]:interval_writes+=1;writes.update(a for a in z[9:11]if a)
        if pc==0x55555555c4e6:
            assert z[3:5]==(47,0) and z[5:9]==(10,7,0,0) and z[11] and not any(z[12:15]);prod=(n,z[11])
        if pc==0x55555555c4e9:
            assert z[3:5]==(10,0)and z[5:9]==(17,0,0,0)and z[11]and not any(z[12:15]);base=(n,z[11])
        if pc==0x55555555c4ed:
            assert z[3:5]==(25,0)and z[5:9]==(10,4,0,0)and z[11] and not any(z[12:15]);a=z[11]
            assert prod[0]==n-2 and base[0]==n-1
            q['instances']+=1
            if previous is not None:
                b,addr=previous
                if not rsi_writes and b==base[1] and not interval_writes:
                    q['same_stack_no_store_no_raw_write']+=1
                    if addr!=a:q['changed_effective_address']+=1
                    if esi_writes==1:q['single_esi_write']+=1
            previous=(base[1],a);interval_writes=rsi_writes=esi_writes=0
            k=prod[1];stack.add(base[1]);prods.add(k);other.add(a)
            if k in assoc:q['producer_ea_repeated']+=1;q['consumer_match']+=assoc[k]==a
            assoc[k]=a
            slot=(k>>2)%128
            if table[slot] and table[slot][0]==k:q['hits128']+=1;q['match128']+=table[slot][1]==a
            table[slot]=(k,a)
    for k,m in [('stack',stack),('producer',prods),('consumer',other)]:
        q['distinct_'+k]=len(m)
        q['possible_'+k+'_overwrites']=sum(any(a+delta in writes for delta in range(-63,8))for a in m)
    q['distinct_stores']=len(writes)
    print('metric,value')
    for k,v in q.items():print(k,v,sep=',')
if __name__=='__main__':main()
