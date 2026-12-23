from pathlib import Path
import csv,statistics as st,sys
here=Path(__file__).resolve().parent
order=['lo','hs','alt','blocks','rand','rare64','rare1024','rare1']
modes=['sel','rev','inc','set','adc','br','indsel','indinc','indadc','indbr']
for tag in sys.argv[1:]or ['initial','repeat']:
    with (here/(tag+'.csv')).open()as f:
        data=list(csv.DictReader(f))
    by={}; checks={}
    for r in data:
        k=r['pattern'],r['mode'],int(r['phase']);i=int(r['round'])
        d=by.setdefault(k,{})
        assert i not in d;d[i]=int(r['ns'])/int(r['n'])
        c=(k[0],i)
        assert checks.setdefault(c,r['result'])==r['result']
    print(tag,len(data),'rows',len(checks),'conditions')
    for label in ['ns','fast','flip']:
        print(label,*modes)
        for p in order:
            results=[]
            for m in modes:
                u,v=by[p,m,3],by[p,m,0]
                ratio=[u[i]/by[p,'adc',3][i]for i in u]
                if label=='ns':results.append(round(st.median(u.values()),2))
                if label=='fast':results.append(sum(x<.45 for x in ratio))
                if label=='flip':results.append(sum(u[i]*2<v[i]for i in u))
            print(p,*results)
