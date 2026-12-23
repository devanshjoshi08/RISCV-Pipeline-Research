import csv,sys
a=list(csv.DictReader(open('fair.csv')))
out=csv.writer(sys.stdout);out.writerow('name level ideal aligned packed packed_split dense_6B chk_4B chk_12B chk_20B lead aligned_lead payload_ratio dense_peak_KiB'.split())
for key in dict.fromkeys((r['name'],r['level']) for r in a):
 d={(r['choice'],r['penalty']):r for r in a if key==(r['name'],r['level'])}
 speed=lambda n,q=0:float(d[str(n),str(q)]['speed'])
 if len(d)<8:break
 r=d['0','0']
 out.writerow([*key,round(speed(0),3),round(speed(0,1),3),round(speed(2),3),round(speed(2,1),3),*[round(speed(i),3)for i in [1,4,12,20]],round(speed(0)/speed(20),3),round(speed(0,1)/speed(20),3),round(int(r['payload'])/int(r['raw']),3),round(int(d['1','0']['peak'])/1024,1)])
