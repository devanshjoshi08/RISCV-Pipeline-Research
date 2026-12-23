from pathlib import Path
import csv
D=Path(__file__).resolve().parent
def rows(s):return list(csv.DictReader((D/(s+'.csv')).open()))
fields='needed base mass global active twice bisect joint checked raised'.split()
print('width,panel,scope,trials,'+','.join(fields))
for w in [2,4]:
    allrows=[]
    for label in ('smol_early','smol_late','qwen_early','qwen_late','all'):
        if label=='all':data=allrows
        else:
            tag=label+'_'+str(w)
            data=rows('fast_'+tag)
            paired=[r for r in rows(tag)if int(r['guard'])]
            for r,t in zip(data,paired,strict=True):
                assert all(r[k]==t[k]for k in ['sid','draw','scope','needed'])
                assert r['base']==t['cond']
                r['joint']=t['joint']
                assert int(r['bisect'])<=int(r['joint'])
            allrows+=data
        for scope in range(3):
            x=[r for r in data if int(r['scope'])==scope]
            print(w,label,scope,len(x),*(sum(int(r[k])for r in x)for k in fields),sep=',')
