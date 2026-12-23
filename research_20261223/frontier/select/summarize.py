import json,csv,itertools,statistics,math
r=list(csv.DictReader(open('forward.csv')))
d={v:k for k,v in json.load(open('cache/tokenizer.json'))['model']['vocab'].items()}
for s,group in itertools.groupby(r,lambda x:x['series']):
 rows=list(group); z=rows[:-1]
 print(s,len(rows),round(statistics.mean(float(x['H'])for x in z),2),sum(x['best']==x['next']for x in z),round(math.exp(-statistics.mean(math.log(float(x['correct_probability']))for x in z)),2),d[int(rows[-1]['best'])])
