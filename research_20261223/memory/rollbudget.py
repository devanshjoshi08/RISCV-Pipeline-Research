import collections,csv,gzip,sys,itertools,statistics
fields=[('none','late'),('path','late'),('path','extra'),('p-w','late'),('p-w','extra')]
spans={}
for r in csv.DictReader(open('data/mdpcover.v2.csv')):
 if r['mode']=='4':
    for k,(a,m) in enumerate(fields):
        if a==r['predictor']:spans[r['trace'],k]=int(r[m+'1'])-int(r[m+'0'])
def parse(t):
 if t=='-':return {}
 return {int(v[0]):tuple(map(int,v[1:])) for v in (z.split(':') for z in t.split('.'))}
def idx(token):
 x=int(token,16)
 return bool(x&0xf00)+2*bool(x&0xf0)+4*bool(x&0xf)
def sizes(d):
 return tuple(max(v)-min(v) for v in zip(*d.values())) if d else (0,)*5
for filename in sys.argv[1:]:
 rows=collections.defaultdict(dict)
 try:
   for r in csv.DictReader(gzip.open(filename,'rt')):
      t=r['trace'];pc=int(r['pc'])
      d=parse(r['scores']);assert sum(1<<m for m in d)==int(r['possible'])
      assert pc not in rows[t]
      rows[t][pc]=(r['key'],r['width'],r['length'],int(r['seen']),int(r['stores']),int(r['late']),r['equations'],d,sizes(d))
 except EOFError:
   if rows:del rows[list(rows)[-1]]
 summary=collections.defaultdict(collections.Counter)
 for t,sites in rows.items():
    alt=next((v for p,v in rows.items() if p[:3]==t[:3] and p!=t),{})
    overlap=matches=exact=invalid=improved=0
    transfer=[0]*5
    for pc,z in sites.items():
       if pc not in alt:continue
       overlap+=z[4]
       other=alt[pc]
       if z[:3]!=other[:3]:continue
       matches+=z[4]
       if not z[7] or not other[7]:continue
       exact+=z[4]
       common=set(z[6].split('.')).intersection(other[6].split('.'))
       if not common:
           invalid+=z[4];continue
       allowed=set(map(idx,common))
       restricted={m:z[7][m] for m in allowed}
       if len(restricted)<len(z[7]):improved+=z[4]
       for k,(old,new) in enumerate(zip(z[8],sizes(restricted))):transfer[k]+=old-new
    print(t,'stores',sum(z[4] for z in sites.values()),'samePC/shape/eligible',overlap,matches,exact,'empty',invalid,'tighter',improved)
    for k,(a,m) in enumerate(fields):
       width=spans[t,k];points=[(z[8][k],pc) for pc,z in sites.items() if z[8][k]]
       ranked=sorted(points,reverse=True)
       bycount=sorted((z[4],pc) for pc,z in sites.items() if len(z[7])>1)
       bylate=sorted((z[5],pc) for pc,z in sites.items() if len(z[7])>1)
       get=lambda p:sum(sites[pc][8][k] for _,pc in p)
       total=sum(v for v,p in ranked)
       assert total<=width,(t,a,m,total,width)
       result=dict(width=width,unary=total,sites=len(sites),ambiguous=len(bycount),active=len(ranked),top1=get(ranked[:1]),top4=get(ranked[:4]),top16=get(ranked[:16]),hot16=get(bycount[-16:]),late16=get(bylate[-16:]),transfer=transfer[k],paired=width if alt else 0)
       summary[k].update(result)
       if k==3:print(' ',a,m,result,'leaders',[(hex(pc),v) for v,pc in ranked[:3]])
 for k,r in summary.items():
    print(*fields[k],dict(r))
