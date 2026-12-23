from branch_reuse_report import *
def report(label):
 q=list(read('readage',label));print(len(q)//140)
 for scope in ['all','near','far']:
   print(scope,'lag misses net fix harm same-net lm alt bim conf noLM thresh joint drop half')
   for k in [1,2,4,8,16,32,64]:
      cells=[sum((r for _,_,r in q if r['lag']==k and r['model']==i and (scope=='all' or (scope=='near')==bool(r['recent']))),collections.Counter()) for i in range(10)]
      a=cells[0];print(scope,k,a['miss'],a['fixes']-a['harm'],a['fixes'],a['harm'],a['same_fix']-a['same_harm'],*[x['fixes']-x['harm'] for x in cells[1:]])
if __name__=='__main__':report(*sys.argv[1:])
