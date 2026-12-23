from hidden_probe_report import *
def allfamilies():
    old=read('T')|read('R')
    repeat=read('Check')
    for k,v in repeat.items():
      for m,t in v.items():
        if m in old[k]: assert t==old[k][m],(k,m)
        else:old[k][m]=t
    globalT=read('Prior0')|read('PriorR')
    for k,v in read('PriorSolo').items():globalT[k].update(v)
    slot=read('Slot0')|read('SlotR')
    assert old.keys()==globalT.keys()==slot.keys() and len(old)==26
    for k in old:
       for r in [*old[k].values(),*globalT[k].values(),*slot[k].values()]:
          assert (r['hits'],r['target'])==(old[k]['tv_only']['hits'],old[k]['tv_only']['target'])
    return {'ref':old,'T':globalT,'slot':slot}
def table():
 for case,suite in allfamilies().items():
   for m in ['tv_only','assert_low','p1','solo','strong','plus32','bim_restore','flip','force1','force3','mark']:
    if not all(m in w for w in suite.values()):continue
    gains=[w['tv_only']['miss']-w[m]['miss'] for w in suite.values()]
    print(case,m,sum(w[m]['miss'] for w in suite.values()),sum(gains),sum(x>0 for x in gains),sum(x<0 for x in gains),sum(w[m]['misswrites']+w[m]['install'] for w in suite.values()))
if __name__=='__main__':table()
