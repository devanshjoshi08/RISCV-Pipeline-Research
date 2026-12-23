import collections as co,csv,sys
def report(files):
 groups=co.defaultdict(co.Counter);detail=co.defaultdict(co.Counter)
 for file in files:
    ds=file.rsplit('-',1)[-1][:-4]
    for row in csv.DictReader(open(file)):
      case=row.pop('case');i=int(row.pop('bucket')); c=co.Counter({k:int(v) for k,v in row.items()})
      assert c['known']+c['unseenmiss']+c['unknt']==c['miss']
      for label in [ds,'all']:
         groups[label].update(c)
         detail[label,i].update(c)
         if i<=3:
           for key in ['miss','known','covered','newtarget']:groups[label]['early'+key]+=c[key]
 fields='total miss newtarget known covered recent alltk weak high unknt unseenmiss earlymiss earlyknown earlycovered'.split()
 print('group',' '.join(fields))
 for label,c in groups.items():print(label,*[c[k] for k in fields])
 for label in ['server','gtrace_v2','all']:
    if label not in groups: continue
    print(label,'bucket total miss newtarget covered prev-branch-wrong-on-covered alltk unseenmiss')
    for i in range(8):
      c=detail[label,i];print('%2d'%i,*[c[k] for k in ['total','miss','newtarget','covered','preverr','alltk','unseenmiss']])
 return groups,detail
if __name__=='__main__':report(sys.argv[1:])
