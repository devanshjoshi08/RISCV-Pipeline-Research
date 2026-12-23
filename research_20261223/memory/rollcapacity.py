import csv,sys,collections,statistics
reference={(r['trace'],int(r['distance']),int(r['barrier'])):r for r in csv.DictReader(open('data/lead.wa2.csv'))}
for path in sys.argv[1:]:
 groups=collections.defaultdict(list)
 for r in csv.DictReader(open(path)):
    x=lambda k:int(r[k]);t=r['trace']
    key=tuple(x(k) for k in ('distance','gate','class','slots'))
    ref=reference[t,key[0],key[1]]
    assert x('unlimited')==x('base')-int(ref['saved']) and x('base')==int(ref['cycles'])
    assert x('unlimited')<=x('lower')<=x('list')<=x('hold')
    rel=lambda a,b:100*(x(a)-x(b))/x('base')
    v=[rel('base','unlimited'),rel('lower','unlimited'),rel('list','unlimited'),rel('hold','unlimited'),rel('list','lower'),rel('base','list'),100*x('blocked')/max(1,x('paid')),x('maxwait')]
    groups[key].append((r['stage'],t,v))
 def show(s,v):print(f'{s:25}',*(f'{x:6.2f}' for x in v))
 print(path,'all relative to unlimited baseline. target gain%, mandatory cost, FCFS cost, hold cost, bracket width, net-list gain, retirement corrections %, maxwait')
 for key,values in groups.items():
    print(key,len(values))
    if key in [(1024,0,13,16),(1024,0,13,8)]:
       for stage,name,v in values:show(name,v)
    for stage in ['first','fresh','v2','phase2','all']:
       keep=[v for s,n,v in values if s==stage or stage=='all']
       if keep:show(stage+' '+str(key),map(statistics.mean,zip(*keep)))
