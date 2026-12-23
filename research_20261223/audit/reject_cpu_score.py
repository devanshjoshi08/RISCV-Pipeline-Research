"""Ratios over matched request groups. B4 paired requests use distinct prompt series."""
import csv,statistics,sys
W=csv.writer(sys.stdout,lineterminator='\n')
W.writerow('model width batch method groupRuns rows dummy needed loads waves prep gemm verify total denseX chainX massX compactX massPairMedian massFaster'.split())
for width in [2,4]:
    for model in ['smol','qwen']:
        try:data=list(csv.DictReader(open(f'reject_{model}_late_{width}_cpu.csv')))
        except FileNotFoundError:continue
        if len(data)!=240:continue
        mode=['dense','chain','mass','conditional','compact','group']
        index={(x['batch'],x['group'],x['rep'],x['mode']):x for x in data}
        assert len(index)==len(data)
        for b in ['1','4']:
            for m in mode:
                r=[x for x in data if x['batch']==b and x['mode']==m]
                base=lambda x,method:index[(b,x['group'],x['rep'],method)]
                assert all((x['needed'],x['qloads'])==(base(x,'dense')['needed'],base(x,'dense')['qloads']) for x in r)
                mean=lambda f:round(statistics.mean(float(x[f])for x in r),3)
                pairs=[float(base(x,'mass')['total'])/float(x['total']) for x in r]
                ratio=lambda method:round(sum(float(base(x,method)['total'])for x in r)/sum(float(x['total'])for x in r),5)
                W.writerow([model,width,b,m,len(r),*[mean(f)for f in ['rows','dummy','needed','qloads','waves','prep','gemm','verify','total']],*[ratio(method)for method in ['dense','chain','mass','compact']],round(statistics.median(pairs),5),sum(x>1 for x in pairs)])
