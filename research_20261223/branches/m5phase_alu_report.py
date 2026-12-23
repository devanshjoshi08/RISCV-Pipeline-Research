import sys,csv,re
from collections import defaultdict,Counter
from statistics import median
from pathlib import Path
arms='natural pre mid post alu_pre alu_post pre257 pre272 post257 post272 pc257 pc266'.split()
def mapping(path):
 table={}; key=None
 for line in open(path):
    found=re.search(r'void loop<(\d+), (\d+)>\(',line)
    if found:
       key=tuple(map(int,found.groups()));first=last=back=None;continue
    if key is None:continue
    s=line.strip().split()
    if len(s)<2 or not re.fullmatch('[0-9a-f]{16}',s[0]):continue
    pc=int(s[0],16)
    if s[1]=='ldapr':first=pc
    if s[1]=='stlr':last=pc
    if s[1]=='b.ne':back=pc
    if s[1]=='ret':
       assert first and last and back and key not in table,(key,s)
       table[key]=(first%128,last%128,(last-first)//4,(back-first)//4+1)
       key=None
 assert len(table)==608,len(table)
 return table
def cpu_summary(path):
 groups=Counter();mismatch=0
 for r in csv.DictReader(open(path)):
    a,b,c,d=[int(r[k])for k in 'tx0 tx1 rx0 rx1'.split()]
    mismatch+=a!=b or c!=d
    groups[a>>12,b>>12,c>>12,d>>12]+=1
 print(path,groups.total(),mismatch,groups.most_common(8))
def parse(path):
 m=defaultdict(dict);t=set();cpu_summary(path)
 for r in csv.DictReader(open(path)):
    k,j,p=[int(r[v])for v in ('kind','q','trial')]
    assert p not in m[k,j];m[k,j][p]=float(r['ns']);t.add(p)
 geom=mapping('temp/m5phase_alu.s') if Path('temp/m5phase_alu.s').exists() else {}
 with open(path.removesuffix('.csv')+'_summary.csv','w')as f:
    w=csv.writer(f);w.writerow('kind q ldap_pc128 stlr_pc128 ip_dist loop med_ns contrast4_ns cheaper20'.split())
    for k,name in enumerate(arms):
       vals=[];deltas=[]
       for j in range(256 if not k else 32):
          a=m[k,j];assert set(a)==t
          v=median(a.values());vals.append(round(v))
          b=m[k,j+4]if (not k and j<252) or (k and j<28)else m[k,j-4]
          d=[a[p]-b[p]for p in t]
          deltas.append(round(median(d)))
          w.writerow([name,j,*geom.get((k,j),['']*4),round(v,4),round(median(d),4),sum(q<-20 for q in d)])
       if k:print(name,*vals)
       else:
          for lo in range(0,256,32):
             print(name,lo+160,*vals[lo:lo+32])
          print('natural dips',[(j+160,z)for j,z in enumerate(deltas) if z<=-15])
for path in sys.argv[1:] or ['m5phase.csv']:
 if 'phase'in path:parse(path)
 else:cpu_summary(path)

