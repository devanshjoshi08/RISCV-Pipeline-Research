import csv,statistics as st,sys
def score(path):
 rows=list(csv.DictReader(open(path)))
 sets={}
 for r in rows:
  sets.setdefault(tuple(int(r[k])for k in ['bits','mode','k']),[]).append(r)
 out=csv.writer(sys.stdout)
 out.writerow(['bits','mode','k','trials','median_ms','mean_ms','mean_waves','mean_proposals','mean_accepted','mean_trials','cpu_ms'])
 for key,vals in sorted(sets.items()):
  times=[float(x['total_ms'])/int(x['emitted'])for x in vals]
  out.writerow([*key,len(vals),st.median(times),st.mean(times),*[st.mean(float(x[k])for x in vals)for k in ['waves','proposed','accepted','attempts','cpu_ms']]])
if __name__=='__main__':score(sys.argv[1])
