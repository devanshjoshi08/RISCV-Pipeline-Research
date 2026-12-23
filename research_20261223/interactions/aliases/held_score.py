#!/usr/bin/env python3
from choice_score import *
from held import keys
FILES=['choices']+['hold_'+m for m in ['late','zero','short','nosp','fast','slow']]
if __name__=='__main__':
    allsets={p:{n:i for q in choices(p+'.csv',check=False).values() for n,i in q.items() if n in keys} for p in FILES if (base/(p+'.csv')).is_file()}
    for name in sorted(keys):
        print(name)
        if name.startswith('605'):pair='tage','oraclel1'
        elif name.startswith('GMS-gms.triangle'):pair='tage','next'
        elif name.startswith('Ligra'):pair='tage','stride'
        elif name.startswith(('602','644')):pair='bimodal','tage'
        else:pair='bimodal','gshare'
        print(' profile         model_delta_pct   raw  byte  full    relative',pair)
        for p,q in allsets.items():
            y=q[name];delta=100*(y['byte']['tage']['cycles']/y['raw']['tage']['cycles']-1)
            print(f' {p:15s} {delta:8.3f}',*[f'{speed(y,m,*pair):8.3f}' for m in MAPS])
