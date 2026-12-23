import csv,sys,statistics
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('model T hot balanced requests internal leaf wrong rel uncertainty ratio candidateFrac single optimistic retained'.split())
for model in ['smol','qwen']:
    data=list(csv.DictReader(open(f'residual_{model}.csv')))
    assert len(data)==192
    V=49152 if model=='smol'else 151936
    for T in ['0','1','all']:
        for k in ['0','16','64']:
            for b in ['0','1']:
                g=[r for r in data if (T=='all'or r['T']==T) and r['hot']==k and r['balanced']==b]
                total=lambda c:sum(int(x[c]) for x in g)
                m=lambda c:round(statistics.mean(float(x[c]) for x in g),6)
                w.writerow([model,T,k,b,len(g),total('internal'),total('leaf'),total('wrong'),m('relative'),m('meanBound'),max(float(x['maxRatio']) for x in g),round(total('candidates')/(V*total('internal')),6),m('single'),m('optimistic'),m('retained')])
