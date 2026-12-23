import sys,csv
def rows(path):
  for row in csv.DictReader(open(path)):yield {k:v if k=='trace' else int(v) for k,v in row.items()}
def group(path):
  data={}
  for r in rows(path):data.setdefault(r['trace'],{})[(r['entries'],r['mode'])]=r
  return data
if __name__=='__main__':
  d=group(sys.argv[1])
  for k,n in [(128,128),(256,208),(384,304)]:
    print('trace',k,'versus',n)
    splits=[]
    for name,m in d.items():
        def hit(k,p):return m[k,p]['hits']
        r=m[k,1]
        x=[r['primary'],hit(n,0),hit(k,1),hit(k,2),hit(k,0),r['same'],hit(k,1)-hit(n,0),r['loadHits']-m[n,0]['loadHits']]
        if k==256:print(name,*x)
        splits.append(x)
    print('sums',*map(sum,zip(*splits)))
