import csv,sys
rows=list(csv.DictReader(open(sys.argv[1])))
out=csv.writer(sys.stdout)
out.writerow('model,b,n,age_tiles,sort_tiles,hold_tiles,fused_tiles,sort_vs_age,fused_vs_sort,hold_vs_sort,sort_p99,fused_p99'.split(','))
for m,b,n in dict.fromkeys((r['model'],r['B'],r['N'])for r in rows):
 q={r['policy']:r for r in rows if r['model']==m and r['B']==b and r['N']==n}
 def ratio(a,z):return round(100*(float(q[z]['weight'])/float(q[a]['weight'])-1),2)
 out.writerow([m,b,n,*[round(float(q[p]['tiles']),3)for p in ['age','sort','hold','fused']],ratio('sort','age'),ratio('fused','sort'),ratio('hold','sort'),q['sort']['p99_gap'],q['fused']['p99_gap']])
