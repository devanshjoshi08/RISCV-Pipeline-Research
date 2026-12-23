import csv,statistics,collections,sys
path=sys.argv[1] if len(sys.argv)>1 else "panel.csv"
p=collections.defaultdict(dict)
for d in csv.DictReader(open(path)):
 mode=d["mode"]
 if path=="pilot.csv" and mode!="seq":mode+=d["width"]+"e"+d["eps"]
 for k in d.keys()-{"mode","hash"}:d[k]=float(d[k])
 p[mode][d["id"]]=d
print("Mode Requests Mean_ms Median_ms Prep_ms Model_ms Verify_us Calls Rows Corrections Accepted Backtrack Tries Speed_Geo Speed_Median Speed_Min Speed_Max")
for mode in sorted(p):
 rows=list(p[mode].values())
 a=[p["seq"][id]["total_ns"]/v["total_ns"] for id,v in p[mode].items()]
 def m(k):return statistics.mean(x[k] for x in rows)
 print(mode,len(rows),*(f"{v:.4f}" for v in [m("total_ns")*1e-6,statistics.median(x['total_ns'] for x in rows)*1e-6,m("prep_ns")*1e-6,m("model_ns")*1e-6,m("verify_ns")*1e-3,m("calls"),m("rows"),m("corrections"),m("accepted"),m("backtrack"),m("tries"),statistics.geometric_mean(a),statistics.median(a),min(a),max(a)]))
if "collapse" in p:
 assert [p["collapse"][i]["hash"]==p["lazy"][i]["hash"] for i in p["collapse"]]==[True]*len(p["collapse"])
 for mode in ["token","lazy","cdf","stop"]:
  g=p[mode];a=[g[i]["total_ns"]/v["total_ns"] for i,v in p["collapse"].items()]
  print(mode,"over collapse",round(statistics.geometric_mean(a),5),"individual",*[round(z,3) for z in a])
