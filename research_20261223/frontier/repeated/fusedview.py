import csv,statistics
rows=list(csv.DictReader(open('fused.csv')))
print('out rows K gpu-INT8 µs tile gpu-8+4 µs tile ratio wall-ratio')
for dims in dict.fromkeys((r['out'],r['rows'],r['in'])for r in rows):
 s=[r for r in rows if (r['out'],r['rows'],r['in'])==dims]
 def best(bits,k='gpu'):return min((statistics.median(float(r[k])for r in s if r['tile']==tile and r['bits']==bits),tile)for tile in('32','64'))
 x,n=best('8');y,m=best('4')
 print(*dims,round(x,1),n,round(y,1),m,round(x/y,3),round(best('8','wall')[0]/best('4','wall')[0],3))
