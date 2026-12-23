#!/usr/bin/env python3
import csv,statistics as s,sys
def read(path):
    rows={}
    for r in csv.DictReader(open(path)):
        k=r.pop('name');m=r.pop('mode');rows.setdefault(k,{})[m]={a:int(b) for a,b in r.items()}
    return rows
def speed(x,a,b):
    return 100*(x[a]['cycles']/x[b]['cycles']-1)
if __name__=='__main__':
    rows=read(sys.argv[1] if len(sys.argv)>1 else 'sector26.csv')
    for r in csv.DictReader(open('fill26.csv')):
        if r['mode']=='broadcast' and r['program'] in rows:
            x=rows[r['program']]['base']
            assert x['cycles']==int(r['cycles']) and x['hits']==int(r['hit']) and x['loads']==int(r['loads'])
    qs=list(rows.values());print('rows',len(qs))
    for name in ('loads','eligible','l0','own','exact','q16','win16','win32','win64','diff16','diff32','diff64','chain16','hot16','stack16','only16'):
        print(name,round(s.mean(x['base'][name]/x['base']['roi']*1000 for x in qs),4))
    def show(a,b):
        t=[speed(x,a,b) for x in qs];extra=[(x[b]['served']-x[a]['served'])*1000/x[a]['roi'] for x in qs]
        print(f'{a:15s} {b:15s} {s.mean(extra):7.2f} {s.mean(t):8.4f} {s.median(t):8.4f} {min(t):8.4f} {max(t):8.4f}')
    print('from            to              serv+/k   avg%   median%   min%   max%')
    for m in qs[0]:
        if m!='base':show('base',m)
    for a,b in [('bytes','win16'),('bytes_l0','win16_l0'),('bytes_l0','win32_l0'),('bytes_l0','win64_l0'),('sector16_bytes','sector16_win16'),('sector16','win16'),('l0_8','win64_l0')]:
        if a in qs[0] and b in qs[0]:show(a,b)
    print('program        bytes→win16   bytes+l0→win16+l0   l0→win64+l0')
    for k,x in rows.items():print(k,*[round(speed(x,a,b),4) for a,b in [('bytes','win16'),('bytes_l0','win16_l0'),('l0_8','win64_l0')]])
