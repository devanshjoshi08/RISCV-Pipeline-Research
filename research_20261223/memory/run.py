#!/usr/bin/env python3
import argparse, csv, gzip, hashlib, pathlib, subprocess, sys
P=pathlib.Path
HERE=P(__file__).resolve().parent
DEFAULT={'first':'/tmp/rsd-cbptime.nDB1RNE5','adj':'/tmp/rsd-cbptime-later.dLMpwvGK','fresh':'/tmp/cbp-chains.w19m1wiB'}
def inputs():
    for stage,root in DEFAULT.items():
        base=P(root)
        for meta in (['windows'] if stage=='first' else ['inputs','extra'] if stage=='adj' else ['inputs']):
            for r in csv.DictReader((base/(meta+'.csv')).open()):
                g=r['group']
                yield dict(id=stage+'_'+g,member=r['member'],first_record={'first':1,'adj':2400001,'fresh':1}[stage],
                     count=r['instructions'],sha256=r['record_sha256'])
def traces(stages,custom=None,check=False):
    manifest=HERE/'data/cbp.csv'
    if not manifest.exists():
        rows=list(inputs())
        with manifest.open('w') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
    for r in csv.DictReader(manifest.open()):
        stage,g=r['id'].split('_',1)
        if stage not in stages: continue
        p= P(custom)/(r['id']+'.gz') if custom else P(DEFAULT[stage])/'windows'/(g+'.gz')
        if not custom:
            ix={'first':'0_0','adj':'0_1','fresh':'1_0'}[stage]
            q=HERE.parent/'scratch/traces/cbp'/f'{g}_{ix}.gz'
            if q.exists():p=q
        if check: assert hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest()==r['sha256'], p
        yield r['id']+'='+str(p)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--stage',default='first')
    ap.add_argument('--inputs');ap.add_argument('--verify',action='store_true')
    ap.add_argument('--exe',default='census')
    ap.add_argument('args',nargs='*')
    a=ap.parse_args();files=list(traces(a.stage.split(','),a.inputs,a.verify));assert files
    subprocess.run([str(HERE/'.build'/a.exe),*a.args,*files],check=True)
