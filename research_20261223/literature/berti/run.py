"""One-core absolute-clock shifts. The two stock Berti clock reads shift together."""
import argparse, csv, hashlib, json, os, subprocess, sys
from build import c,root,o,name,sha

def one(case,mode,shift,shadow,cache):
    exe=c/'guard'/name if mode=='stock' else o/mode
    trace=root/'scratch/timed'/(case+'.trace')
    prefix=o/f'{case}-{mode}-{shift}-{shadow}'
    def path(ext):return str(prefix)+'.'+ext
    if not cache:
        env=dict(os.environ,BERTI_ORIGIN=str(shift),BERTI_SHADOW=str(shadow),BERTI_OUT=path('observed'))
        cmd=[exe,'--hide-heartbeat','-w','500000','-i','1000000','--json',path('json'),trace]
        with open(path('log'),'w')as log:subprocess.run(cmd,cwd=o,check=True,stdout=log,env=env)
    assert 'Simulation complete CPU 0'in open(path('log')).read()
    roi=json.load(open(path('json')))[0]['roi']
    stats=roi['cores'][0]
    assert 1000000<=stats['instructions']<=1000008
    digest=hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()
    counts=['']*14 if mode=='stock' else [int(v)for row in csv.reader(open(path('observed')))for v in row]
    assert len(counts)==14
    perf=[stats['instructions'],stats['cycles'],sum(stats['mispredict'].values())]
    for k in ['cpu0_L1D','cpu0_L2C','LLC']:
        perf.append(roi[k]['LOAD']['miss'][0])
    for k in ['cpu0_L1D','cpu0_L2C']:
        perf.extend(roi[k][x] for x in ['prefetch issued','useful prefetch'])
    return [case,mode,shift,shadow,*perf,*counts,digest,sha(trace),sha(exe)]

def main():
    a=argparse.ArgumentParser()
    a.add_argument('cases',nargs='+')
    a.add_argument('--read',action='store_true')
    a.add_argument('--control',action='store_true')
    a=a.parse_args()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['case','mode','shift','shadow','instructions','cycles','errors','l1d_miss','l2_miss','llc_miss','l1d_issues','l1d_useful','l2_issues','l2_useful',
                *[phase+'_'+field for phase in ('warm','roi')for field in ('queries','nonempty','changed','first_stride','first_cycle','changed_state','first_state')],'roi_sha','trace_sha','exe_sha'])
    for case in a.cases:
        choices=[('stock',0,0),('native',0,32768),('native',32768,0),('wide',65536,0),('wide',98304,0)]
        if a.control: choices.extend([('native',65536,0),('native',1,0)])
        seen={}
        for k in choices:
            row=one(case,*k,a.read)
            seen[k[:2]]=row[-3]
            w.writerow(row);sys.stdout.flush()
            if k[:2]==('native',0):assert seen['native',0]==seen['stock',0]
            if k[:2]==('wide',98304):assert seen['wide',65536]==seen['wide',98304]
if __name__=='__main__':main()
