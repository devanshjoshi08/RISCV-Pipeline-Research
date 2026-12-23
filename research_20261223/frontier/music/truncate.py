"""One-step stale top-k proposal calibration screen on shared CPU data."""
import sys
sys.path.insert(0,'../../rescore')
from data import *
import csv
def one(tag,out):
 a,x,w,g=data(tag)
 cut=12 if tag.startswith('music') else 7
 for cohort in ['train','screen']:
  mask=(a['lane']<cut)==(cohort=='train')
  old=a['old'][mask]
  p=probs(a['actual'][mask],50)
  for k in [12,20,28,36,44,50,60,80,128]:
   for tau in [.75,.9,1.,1.2,1.4,1.8]:
    q=probs(old/tau,k)
    z=score(p,q,n=128)
    out.writerow([tag,cohort,len(q),k,tau,*[np.mean(z[t])for t in ['joint','heads','bc']],np.mean((q*(p>0)).sum(-1).prod(-1)),np.mean((p*(q>0)).sum(-1).prod(-1))]);sys.stdout.flush()
if __name__=='__main__':
 out=csv.writer(sys.stdout)
 out.writerow('tag,cohort,n,k,tau,joint,independent,bc,shared_q,shared_p'.split(','))
 for tag in ['music-t','voice-t']:one(tag,out)
