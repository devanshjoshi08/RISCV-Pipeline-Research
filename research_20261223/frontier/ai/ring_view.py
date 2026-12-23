import csv,sys,itertools
print(' '*30, ' '.join(f'{k:>6}' for k in ('LRU','MRU16','stream','+16','coord','+16','sLRU','+1','uni')))
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:(r['name'],r['width'],r['kb'])):
 a,w,b=key
 if b!=sys.argv[2] or (len(sys.argv)>3 and w!=sys.argv[3]):continue
 rows={r['mode']:r for r in items}; r=rows['lru']
 def val(k,f):return int(rows[k][f])*1e3/int(rows[k]['n'])
 def cost(k):return sum(val(k,f) for f in ['read','write'])
 print(f'{a[:15]:15s} {int(w):2d}',*(f'{int(r[q])/int(r["refs"])*100:4.1f}' for q in ['owned','dual']),*(f'{cost(k):6.1f}' for k in rows))
