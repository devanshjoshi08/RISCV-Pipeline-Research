"""Cross-check E18 serial masks and update distances using packed retirements."""
from collections import deque
from e19_verify import groups, index, check, sat


def replay(seq, mask, delay):
    base,glob,choose={},{},{}
    pending=deque()
    misses=bads=badg=votes=stale=0
    for n in range(len(seq)+1):
        # Service just before the next prediction, after D intervening
        # predictions. Stop at the last measured service without draining.
        if n>delay:
            i,j,k,a,b,y=pending.popleft()
            x=base.get(i,2)
            z=glob.get(j,2)
            if a!=b:
                stale+=a!=x//2 or b!=z//2
                choose[k]=sat(choose.get(k,1),b==y)
            base[i]=sat(x,y)
            glob[j]=sat(z,y)
        if n==len(seq):
            break
        w,h,y=seq[n]
        i=w if mask&1 else w%512
        j=(w,h) if mask&2 else (w%1024)^h
        k=w if mask&4 else w%512
        if mask==8:
            k=(w^(w//512))%512
        a=base.get(i,2)//2
        b=glob.get(j,2)//2
        selected=(a,b)[choose.get(k,1)//2]
        misses+=selected^y
        bads+=a^y
        badg+=b^y
        votes+=a^b
        pending.append((i,j,k,a,b,y))
    return len(seq),misses,bads,badg,votes,stale


def main():
    archived=index('e18/collision.csv','program','removed','delay')
    check(len(archived)==396,'grid size')
    total=[0]*9
    completed=0
    for (mode,program),rows in groups():
        if mode!='observations':
            break
        seq=[]
        h=0
        for row in rows:
            if row.startswith('B18 '):
                parts=row.split()
                word,y=int(parts[3])//4,int(parts[7])
                seq.append((word,h,y))
                h=(h*2+y)%1024
        for distance in (0,1,3,6):
            for mask in range(9):
                ref=archived[program,str(mask),str(distance)]
                actual=replay(seq,mask,distance)
                keys='branches chosen_miss pc_miss global_miss disagreements stale_serviced_votes'.split()
                check(actual==tuple(int(ref[k]) for k in keys),(program,mask,distance,actual))
                completed+=1
                if distance==0:
                    total[mask]+=actual[1]
    check(completed==396,'test coverage')
    print('Matched E18 branch, error, disagreement and stale-vote counts for all',completed,'rows.')
    print('Immediate chosen errors by mask 0 through 8',*total)


if __name__=='__main__':
    main()
