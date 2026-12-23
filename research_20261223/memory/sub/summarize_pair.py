import collections,sys,csv
def percent(a,b):
   return round(100*a/b,3) if b else '-'
def ratio(a,b):
   return round(a/b,3) if b else '-'
for src in sys.argv[1:]:
 print(src)
 base={}
 for row in csv.DictReader(open(src)):
   d={k:(int(v) if v.lstrip('-').isdigit() else v) for k,v in row.items()}
   k=tuple(d[f] for f in ('case','mode','config','early'))
   code=tuple(d[f] for f in ('tag','bw','floor'))
   if not any(code):
      base[k]=d
      print(*k,d['cycles'],'load',d['issued'],'xhit',d['hx'],'xf',d['fx'],'xq',d['wx'],'hit-short%,word%,nostart%,nocheck%',*(percent(d[t],d['hx']) for t in ('hshort','hword','hunstarted','hunchecked')),'hit-child',d['huse'],d['hfast'],d['hfastload'])
      if 'hrMissing' in d:
         print('   own-after,at,missing,tag-after,firstchild early',*(d[k]for k in ('hrEarlier','hrSame','hrMissing','hrBeforeTag','hrChildEarly','hrChildNoTag','hrChildNoResp','hrLoadEarly')), 'wq',d['wqConfirmed'],d['wqCross'])
   else:
      b=base[k]
      print('  ',*code,'cycles',d['cycles'],percent(d['cycles']-b['cycles'],b['cycles']),'% paired xhit',d['focus'],'delta/child/load/fload+short',*(ratio(d[t],d[j])for t,j in (('delta','focus'),('usedelta','useCommon'),('loaddelta','loadsame'),('lfsdelta','lfs'))))
