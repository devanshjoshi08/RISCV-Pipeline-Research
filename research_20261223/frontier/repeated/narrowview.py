import csv,statistics
rows=list(csv.DictReader(open('narrow.csv')))
print('out rows K gpu8 µs tile gpu4 µs tile speed8/4 paired upper bound')
for dims in dict.fromkeys((r['out'],r['rows'],r['in'])for r in rows):
 s=[r for r in rows if (r['out'],r['rows'],r['in'])==dims]
 def best(bits):return min((statistics.median(float(r['gpu'])for r in s if r['tile']==tile and r['bits']==bits),tile)for tile in('32','64'))
 x,n=best('8');y,m=best('4')
 print(*dims,round(x,1),n,round(y,1),m,round(x/y,3),round(2*x/(x+y),3))
