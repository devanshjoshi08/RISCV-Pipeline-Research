"""Execute on the local Verilated core. No trace or image is written to the archive here."""
import hashlib,sys,csv,subprocess,resource,argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
assert __debug__
ap=argparse.ArgumentParser()
for k in ('root','inputs','out'):ap.add_argument(k,type=Path)
ap.add_argument('--native',action='store_true')
ap.add_argument('--jobs',type=int,default=3)
ap.add_argument('--resume',action='store_true')
ap.add_argument('--fold',action='store_true')
ap.add_argument('--loop',action='store_true')
ap.add_argument('--new-inputs',action='store_true')
ap.add_argument('--rotate',type=int,choices=range(9))
ap.add_argument('--full-only',action='store_true')
ap.add_argument('--pair-only',action='store_true')
args=ap.parse_args()
assert sum([args.fold,args.native,args.loop])<=1
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
args.out.mkdir(exist_ok=args.resume)
binary=args.root.resolve()/'obj_dir/VTop'
assert binary.is_file()
modes={'native':[]} if args.native else {'raw':[],'long':['+tc_p12'],'joint':['+tc_short'],'projection':['+tc_local']}
if args.fold:
    modes={m:['+tc_mode='+str(i)] for i,m in enumerate(('identity','stride','code','shuffled'))}
if args.loop:
    modes={m+suffix:['+loop_rule='+str(i)]+args_ for i,m in enumerate(('base','exit','both'))
           for suffix,args_ in [('',[]),('J',['+tc_short'])]}
if args.full_only:
    assert args.loop
    modes={k:modes[k] for k in ['both','bothJ']}
if args.pair_only:
    modes={k:modes[k] for k in ['raw','joint']}
if args.rotate is not None:
    for flags in modes.values(): flags.append('+rotate='+str(args.rotate))
rows=list(csv.DictReader((args.inputs/'manifest.csv').open()))
assert len(rows)==len({r['program'] for r in rows})==(len(rows) if args.new_inputs and len(rows)>0 else 45)
for r in rows:
    p=r['program']
    for ext in ('rom','hex','trace'):
        data=(args.inputs/(p+'.'+ext)).read_bytes()
        assert hashlib.sha256(data).hexdigest()==r[ext+'_sha256'],(p,ext)
    binfile=(args.inputs/(p+'.rom')).read_bytes()
    assert b''.join(bytes.fromhex(x)[::-1] for x in (args.inputs/(p+'.hex')).read_text().splitlines())==binfile
def run(job):
    p,m=job
    name=p+'_'+m
    path=args.out/(name+'.log')
    if args.resume and path.exists():
        assert 'OBS cycles=' in path.read_text() and 'done=1' in path.read_text()
        return 0
    trace=args.inputs.resolve()/(p+'.trace')
    rom=args.inputs.resolve()/(p+'.hex')
    with path.open('x') as log:
        r=subprocess.run([binary,trace,'+ROM='+str(rom),*modes[m]],stdout=log,stderr=subprocess.STDOUT,timeout=300)
    print(p,m,r.returncode,flush=True)
    return int(r.returncode!=0)
jobs=[(r['program'],m) for r in rows for m in modes]
with ThreadPoolExecutor(args.jobs) as pool:
    failures=sum(pool.map(run,jobs))
print('Finished',len(jobs),'jobs and',failures,'failures')
if failures:sys.exit(1)
