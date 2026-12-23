from branch_reuse_report import *
def report(label):
 v=list(read('cascade',label));print('cases',len(v)//85)
 names='pc pcconf prevpath flow age calibrated errorpc errordist surprised errconfidence pcerror only earlier exact mag global last4'.split()
 print('group n errors hindsight support8',*names)
 for g in [0,1,2,3,4,'0:3']:
   vals=[sum((row for ds,c,row in v if row['model']==i and (row['group']==g or (g=='0:3' and row['group']<4))),collections.Counter()) for i in range(17)]
   print(g,*[vals[0][k] for k in ['n','miss','best','regular']],*[r['fixes']-r['harm'] for r in vals])
if __name__=='__main__':report(*sys.argv[1:])
