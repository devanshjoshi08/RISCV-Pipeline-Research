"""Reconstruct per-site diagnostics from event logs; only score truth after prediction.
Wait lag cycles past execution for all predictors and previous-training labels.
Run position references use ground truth only to classify error modes afterwards.
"""
from collections import Counter,defaultdict
import gzip,glob,csv,sys,heapq
def read(f):
    events=defaultdict(list)
    for l in gzip.open(f,'rt'):
        z=list(map(int,l.split()));assert len(z)==45 and z[3]<z[4]
        events[z[0]].append(z)
    return events
def adj(a,good):return min(7,max(-7,a+(1 if good else -1)))
def evaluate(events,lag):
    truth=exit_known=0
    role=[0,0];util=0;pending=[];c=Counter()
    for x in sorted(events,key=lambda z:z[2]):
        n,t=x[2],x[3]
        while pending and pending[0][0]<=t:
            _,k,z,r,v=heapq.heappop(pending)
            if z[34]!=2:continue
            if z[37]==z[38]:exit_known=max(exit_known,k)
            elif r:
                for i in range(2):role[i]=adj(role[i],z[37+i]==r)
            if v is not None and v!=z[7]:util=adj(util,v==z[10])
        rank=n-exit_known if exit_known else 0
        pred={}
        if 1<=rank<=255 and abs(x[11])>=5 and x[12]!=66 and max(role)>=5 and min(role)<5:
            idx=int(role[0]>role[1])
            for j,mode in enumerate(['rat','ret']):
                off=14+5*idx+10*j
                if x[off] and rank<=x[off+4]<=255:
                    pred[mode]=(rank==x[off+4])==(x[11]>0)
                    if mode=='rat' and util>=2:pred['arb']=pred[mode]
        heapq.heappush(pending,(x[4]+lag,n,x,rank,pred.get('rat')))
        if x[1]>400000:
            c['events']+=1
            for mode,b in pred.items():
                c[mode+'_n']+=1
                if b!=x[7]:c[mode+('_saved' if b==x[10] else '_lost')]+=1
            if x[7]!=x[10]:
                c['err']+=1;c['eq']+=x[37]==x[38];c['none']+=x[5]<=truth;c['one']+=x[5]>truth>=x[6];c['two']+=x[6]>truth
                i=int(x[41]>x[42]) # older actual writer is a diagnostic proxy for bound
                c['rank']+=x[37+(1-i)]==n-truth;c['same_run']+=exit_known==truth
                c['ready']+=x[43+i]+lag<=t
                c['rat_exact']+=x[14+5*i] and x[16+5*i]==x[41+i]
                c['ret_exact']+=x[24+5*i] and x[26+5*i]==x[41+i]
                c['age64']+=x[1]>=x[41+i]+64;c['idiom']+=x[8]
        if x[34]==2 and x[37]==x[38]:truth=n
    return c
if __name__=='__main__':
    keys='profile trace pc events err eq none one two rank same_run ready rat_exact ret_exact age64 idiom rat_n rat_saved rat_lost ret_n ret_saved ret_lost arb_n arb_saved arb_lost'.split()
    out=csv.writer(sys.stdout,lineterminator='\n');out.writerow(keys)
    for f in sorted(glob.glob('anchor_events/*.gz')):
        p,t,policy,lag,_=f.split('/')[-1].split('.')
        for pc,x in sorted(read(f).items()):
            c=evaluate(x,int(lag[3:]));out.writerow([p,t,hex(pc)]+[c[k] for k in keys[3:]])
