"""Generate actual histories without labeling their context bits externally."""
import csv,sys,itertools
from collections import defaultdict
assert __debug__
def block(w,k):return (0,)*(2*w+k)+(1,)
def terms(w,h,m):return (block(w,0) if m<0 else block(w,1)*m+block(w,0)*h+block(w,h))
def model(w,h,m,init):
    # No tags, cold misses, or allocation. One branch, immediate update.
    word=terms(w,h,m)
    prev=sum(y<<j for j,y in enumerate(reversed(word[-2*w:])))
    mask=(1<<w)-1
    c=defaultdict(lambda:init);r=defaultdict(lambda:init)
    def state():
        return prev,tuple(sorted(c.items())),tuple(sorted(r.items()))
    for turn in range(4*h+4):
        first=state()
        d0=defaultdict(lambda:[0,0]);d1=defaultdict(lambda:[0,0])
        misses=[0,0]
        for y in word:
            low=prev&mask
            split=(low,low==(prev>>w))
            d0[low][y]+=1;d1[split][y]+=1
            for i,(table,k) in enumerate([(c,low),(r,split)]):
                x=table[k]
                misses[i]+=(x>=h)!=y
                table[k]=min(2*h-1,max(0,x+(1 if y else -1)))
            prev=((prev<<1)|y)&((1<<(2*w))-1)
        if first==state():break
    else:raise AssertionError('period not reached')
    assert len(d0)==w+1 and len(d1)==w+2
    static=[sum(min(v) for v in table.values()) for table in (d0,d1)]
    if m<0:
        assert misses==static==[1,0]
    else:
        assert static==[m+h+1,m+h]
        assert misses==[m+h+1,2*m+h+1]
    return len(word),*static,*misses
def witness():
    for w,h,m in itertools.product([2,3,4,8,16,32],[2,3,4,8,16],[-1,0,1,2,4,16]):
        values={model(w,h,m,i) for i in range(2*h)}
        assert len(values)==1
        yield (w,h,m,*values.pop())
if __name__=='__main__':
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['width','threshold','extra_blocks','period','static_raw','static_repeat','adaptive_raw','adaptive_repeat'])
    writer.writerows(witness())
