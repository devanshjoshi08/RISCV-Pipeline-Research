"""Compare every matched pair of interest without pooling dissimilar runs."""
from pathlib import Path
import csv,sys,math
from statistics import mean
root=Path(__file__).resolve().parents[1]
if not __debug__: raise RuntimeError('checks required')
def load(paths):
    results={}
    for path in paths.split():
        with (root/(path+'.csv')).open() as f:
            for r in csv.DictReader(f):
                key=r['model']+r['mode']
                previous=results.setdefault(key,{}).setdefault(r['program'],r)
                assert previous==r
    return results
def g(x):return 100*math.expm1(mean(map(math.log,x)))
def pct(c,r):return int(c['cycles'])/int(r['cycles'])
def score(label,res,test,base,exclude=()):
    aa,bb=res[test],res[base]
    assert aa.keys()==bb.keys()
    ratios=[];miss=[];mpki=[]
    for p in sorted(aa.keys()-set(exclude)):
        a,b=aa[p],bb[p]
        for field in ('sha256','conditional','instructions','sweep'):assert a[field]==b[field],(p,field)
        ratios.append(pct(a,b))
        miss.append(int(a['direction_miss'])-int(b['direction_miss']))
        mpki.append(1000*miss[-1]/int(a['instructions']))
    w,t,l=(sum(v<1 for v in ratios),ratios.count(1),sum(v>1 for v in ratios))
    print(f'{label:21s} {test:4s} / {base:4s} {len(aa)-len(exclude):2} {g(ratios):+9.5f} {w:2d}/{t:2d}/{l:2d} {sum(miss):+7d} {mean(mpki):+9.5f} {g(sorted(ratios)[1:]):+9.5f}')
def main(end):
    print('group                 test / base  n  cycles_%    W/T/L   errors     dMPKI   no_best')
    dev='e23/stage23'
    new='e23/unseen23'
    for group,paths in [('dev',dev),('transfer',new),('all',dev+' '+new)]:
        data=load(paths)
        for model in ('ct30','ct32','ct33'):score(group,data,'ct31',model)
        score(group,data,'ct33','ct30')
        if group=='all':
            score('omit duff init',data,'ct31','ct30',('duff',))
            score('also cover',data,'ct31','ct30',('duff','cover'))
            score('also memcpy/memset',data,'ct31','ct30',('duff','cover','statemate','fdct'))
        if group=='transfer':
            score('omit duff+cover',data,'ct31','ct30',('duff','cover'))
            score('omit best four',data,'ct31','ct30',('duff','cover','expint','stringsearch1'))
    for group in ['ageclear','unseenSweep','inputA','inputB']:
        score(group,load('e23/'+group),'ct31','ct30')
    for group in ['secondary','unseenAlt']:
        d=load('e23/'+group)
        for x in ['cl','wg']:score(group,d,x+'31',x+'30')
    for suffix in ('4','64','256'):
        data=load(' '.join('e26/shift'+g+suffix for g in ('old','ext','pad')))
        score('relocated '+suffix,data,'ct31','ct30')
    score('repeated',load('e26/repeated'),'ct31','ct30')
    if end<25:return
    for cohort,stem in [('Dev',dev),('New',new),('Both',dev+' '+new)]:
        files='e25/loops'+cohort if cohort!='Both' else 'e25/loopsDev e25/loopsNew'
        d=load(files+' '+stem)
        for a,b in [('ct31','cl30'),('cl31','cl30'),('xl31','xl30'),('cl31','ct30'),('cl31','ct31')]:
            score('loop '+cohort,d,a,b)
        if cohort!='New':
            score('omit matmult '+cohort,d,'ct31','cl30',('matmult-int',))
    if end<27:return
    for cohort in ['Dev','New','Both']:
        d=load('e27/guard'+cohort if cohort!='Both' else 'e27/guardDev e27/guardNew')
        for base in ('ct30','ct35','ct36','ct37','cl30'):score('guard '+cohort,d,'ct31',base)
        score('guard '+cohort,d,'cl31','cl30')
        score('guard '+cohort,d,'cl31','ct30')
    if end<29:return
    for prefix,files in [('guard','e27/guard'),('clear','e29/clear')]:
        for cohort in ['Dev','New','Both']:
            if prefix=='guard' and cohort!='Both':continue
            d=load(files+cohort if cohort!='Both' else files+'Dev '+files+'New')
            for omit in ((),('matmult-int',)):
                if omit and cohort!='Both' or not omit and prefix=='guard':continue
                label=prefix+' '+cohort+(' -mat' if omit else '')
                for base in ('ct30','ct35','ct36','ct37','cl30'):
                    score(label,d,'ct31',base,omit)
                score(label,d,'cl31','cl30',omit)
    if end<30:return
    for cohort in ('Dev','New','Both'):
        d=load(' '.join(name+suffix for name in ('e27/guard','e30/gehl') for suffix in (['Dev','New'] if cohort=='Both' else [cohort])))
        for omit in ((),('matmult-int',)):
            if omit and cohort!='Both':continue
            label='GEHL '+cohort+(' -mat' if omit else '')
            for ref in ('wg30','wg35','wg36','ct30','ct31'):
                score(label,d,'wg31',ref,omit)
            score(label,d,'ct31','wg30',omit)
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 30)
