import csv,collections,statistics,sys
base={r['trace']:r for r in csv.DictReader(open('data/writecheck.sp1.csv')) if r['mode']=='2'}
for path in sys.argv[1:]:
 print(path,'requests lower/upper%, all-hit speed target %, 384 lead %, 1024 gated %, work/span, common overlap, slots LB, window width, affected, D384 impossible%, D384 common, D384 slots LB')
 grouped=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(path)):grouped[r['stage']][r['trace']][int(r['distance']),int(r['barrier'])]=r
 def vals(t,d):
    x=lambda k,i=1024,b=0:int(d[i,b][k])
    z=base[t]
    assert x('cycles')==int(z['cycles']) and x('misses')==int(z['miss1'])
    for (i,b,name) in [(1024,0,'flat'),(384,0,'d384'),(1024,1,'gated')]:
      assert x('cycles')-x('saved',i,b)==int(z[name]),(t,i,b,z)
    assert x('possible')==x('mandatory') and x('saved')==x('gain')
    return [*(100*x(k)/max(1,x('misses')) for k in ['mandatory','upper']),100*x('gain')/x('cycles'),*(100*x('saved',i,b)/max(1,x('gain')) for i,b in [(384,0),(1024,1)]),x('required_latency')/(x('cycles')-x('gain')),x('peak'),x('must_slots'),x('window_length'),int(x('peak')<x('must_slots')),100*(x('mandatory')-x('possible',384))/max(1,x('mandatory')),x('peak',384),x('must_slots',384)]
 def show(t,v):print(f'{t:23}',*(f'{x:5.1f}'for x in v))
 for k,group in grouped.items():
    all=[]
    for t,d in group.items():
      if len(d)!=18:continue
      v=vals(t,d);show(t,v);all.append(v)
    if all:show(k+' '+str(len(all)),map(statistics.mean,zip(*all)))
