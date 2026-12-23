from algebra import L,footprint
import csv,sys
def record(w,k,kind,slots,patterns):
    shifts={x-y for q in patterns for x in q for y in q}
    eligible=slots-len({x%slots for x in shifts})
    least=next(b for b in range(max(map(len,patterns)),slots+1) if not any(d and not d%b for d in shifts))
    w.writerow([k,kind,slots,len(set().union(*patterns)),min(map(len,patterns)),max(map(len,patterns)),eligible,least])
if __name__=='__main__':
    w=csv.writer(sys.stdout)
    w.writerow('k kind slots union min max unpaired_delta_count first_modulo'.split())
    for k in (6,7,8,9,10,16):
        raw,pre,n=footprint(L,k,128)
        patterns=[]
        for d in range(k):
            lag={0}|{(h-d+k-1)//k for h in L}
            patterns.append(lag|{x-1 for x in lag})
        assert set().union(*patterns)==pre|{-1}
        record(w,k,'taps',n,[raw|{0}]);record(w,k,'any_slot',n,patterns)
        record(w,k,'forward_group',n,[pre]);record(w,k,'recovery_group',n,[pre|{-1}])
