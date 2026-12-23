from branch_reuse_report import *
rules=['raw','cal','const40','map','packed','pmap','merge','pmerge','early','late']
def summarize(label):
 rows=list(read('hazard',label))
 print('hazard',label,len(rows)//50)
 for bucket in ['any','multi',2,3,4]:
    def ok(n):return n==bucket or (bucket=='multi' and n>1) or bucket=='any'
    q=[sum((r for d,c,r in rows if ok(r['slots']) and r['rule']==rule),collections.Counter()) for rule in range(10)]
    print(bucket,*[str(k)+'='+str(q[0][k]) for k in 'duplicate blocks control bad hidden issued used disagree'.split()])
    print('rule path_exhidden dir extra masked addr same Δpath Δdir Δaddr')
    for i,r in enumerate(q):
      s=q[{3:1,5:4,2:1,6:3,7:5,8:3,9:3}.get(i,0)]
      print(rules[i],r['path']-r['hidden'],r['dir'],r['extra'],r['masked'],r['addr'],r['same'],*[s[k]-r[k] for k in ['path','dir','addr']])
if __name__=='__main__':summarize(*sys.argv[1:])
