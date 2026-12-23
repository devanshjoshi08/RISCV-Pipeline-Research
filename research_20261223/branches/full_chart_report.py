from branch_reuse_report import read
from collections import Counter
import sys
def report(label):
 V=list(read('fullchart',label));keys='n seen raw path blind split moved tag multi alt pathalt cross strict'.split()
 print(label,len(V)//31,*keys)
 for i in [0,29,30,1,2,3,4,6,8,10,15,18,22,26,28]:
    s=sum((r for d,c,r in V if r['k']==i),Counter())
    print(i,*[s[k] for k in keys])
if __name__=='__main__':
 for lab in sys.argv[1:] or ['P']:report(lab)
