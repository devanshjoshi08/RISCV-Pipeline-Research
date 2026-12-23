from branch_reuse_report import read
from collections import Counter
import sys
def report(label):
 v=list(read('chart',label))
 keys='count wrong sameblind opp identical path blind direct moved other opp_err blind_err correctable miss_err'.split()
 print(label,len(v)//33,*keys)
 for k in [0,29,30,31,32,1,2,3,4,5,6,8,10,15,20,28]:
    z=sum((r for d,c,r in v if r['k']==k),Counter());print(k,*[z[k] for k in keys])
if __name__=='__main__':
 for s in sys.argv[1:] or ['P']:report(s)
