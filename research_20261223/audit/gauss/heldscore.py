import csv,statistics
all=list(csv.DictReader(open("held.csv")))
assert len(all)==64
print("width method mean_ms calls rows accepted")
for w in [4,8]:
 for method,name in enumerate(["clean","epsilon","score.clip","score.raw"]):
  rows=[r for r in all if int(r["width"])==w and int(r["eps"])==method]
  def avg(k):return statistics.mean(float(r[k]) for r in rows)
  print(w,name,round(avg("total_ns")*1e-6,2),avg("calls"),avg("rows"),avg("accepted"))
