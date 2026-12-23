import csv,sys,collections,statistics
for path in sys.argv[1:]:
 rs=list(csv.DictReader(open(path)))
 def value(r):
    x=lambda k:int(r[k]); ratio=lambda k,b:x(k)*100/max(1,x(b))
    base=x("read")+x("write")
    return [x("lines"),ratio("dirty","lines"),ratio("whole_nofetch","lines"),ratio("known_original","dirty"),ratio("silent_lines","dirty"),ratio("restore_lines","dirty"),ratio("silent_sector","write"),ratio("restore_sector","write"),ratio("own","read"),100*x("own")/max(1,base),100*x("own_after_ld")/max(1,base),100*x("own_dirty_full")/max(1,base)]
 print(path,'closed spans, dirty%, fullself%, known%d, silent%d, restored%d, silent%sec, restored%sec, own%read, own%R+W, ownLoad%R+W, ownNoMerge%R+W')
 m=collections.defaultdict(list)
 def show(k,v):print(k.ljust(24),*(f'{x:5.2f}' for x in v))
 for r in rs:
    if r['open']!='0':continue
    k=(int(r['kb']),int(r['sector']))
    m[k].append(r)
    if k==(48,16):show(r['trace'],value(r))
 for k,g in m.items():
    keep=[r for r in g if int(r['lines'])>=1000]
    if keep:
       show(str(k)+' mean '+str(len(keep)),map(statistics.mean,zip(*map(value,keep))))
    assert not any(int(r['value_gaps']) for r in g)
