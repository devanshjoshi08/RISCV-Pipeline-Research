"""Reproduce the TAGE-SC-L timeline in RAM and score all-source closure."""
from pathlib import Path
import sys,os,tempfile,csv,subprocess,time,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'multi'))
sys.dont_write_bytecode=True
import timing
def makeprobe():
    profile=os.environ.get('PROFILE','large')
    assert profile in ('large','pip')
    tmp=here.parent/'multi/.tmp'/profile/'probe'

    if not tmp.exists():
        tmp.parent.parent.mkdir(exist_ok=True)
        timing.build(timing.source_root()/profile,tmp.parent,crack=True,customize=timing.customize)
    print('probe',hashlib.sha256(tmp.read_bytes()).hexdigest(),flush=True)
    return tmp
def timeline(probe,p,options=()):
    env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK='2',MULTI='7',RECORD_TIMING='1')
    with tempfile.TemporaryDirectory(dir=here) as stage:
        fifo=Path(stage)/'timing.bin';os.mkfifo(fifo)
        with (Path(stage)/'log').open('w+b') as log, open(fifo,'rb',buffering=0,opener=lambda p,f:os.open(p,f|os.O_NONBLOCK)) as fp:
            with subprocess.Popen([probe,*options,p],env=env,cwd=stage,stdout=log,stderr=subprocess.STDOUT) as run:
                buf=bytearray()
                while run.poll() is None:
                    b=fp.read(262144)
                    if b:
                        buf.extend(b);os.set_blocking(fp.fileno(),True)
                        buf.extend(fp.read());break
                    else:time.sleep(0.002)
                if not buf:buf.extend(fp.read() or b'')
            log.seek(0);txt=log.read().decode()
            if run.returncode:raise RuntimeError(txt[-2000:])
            v,=[line for line in txt.splitlines() if line.startswith('WINDOW_AUDIT ')]
            stats=dict(zip(timing.COLS,map(int,v.split()[1:]),strict=True))
            assert len(buf)%56==0 and len(buf)>=56*stats['instructions']
            return buf,stats
def main():
    source,out,narrow,*names=sys.argv[1:]
    prog=here/(source+'.tmp')
    subprocess.run(['clang++','-O3','-std=c++20','-Wall',here/(source+'.cc'),'-lz','-o',prog],check=True)
    probe=makeprobe()
    paths={n:p for g in ['cbp','cbp_extra'] for p,n,count in timing.inputs(g,'*' if any(not n.endswith('_0') for n in names) else '0') if count==2400000}
    options=('-w','256','-F','8,2,1,1,1','-A','6','-M','3') if int(narrow) else ()
    tmp=here/(out+'.tmp')
    start=time.monotonic();first=None
    with tmp.open('w') as w:
        for n in names or paths:
            p=paths[n];buf,s=timeline(probe,p,options)
            result=subprocess.check_output([prog,p,n,str(s['cond']),str(s['misses']),str(s['charge'])],input=buf,env=dict(os.environ,ROI_CYCLES=str(s["roi_cycles"]))).decode()
            del buf
            header,rows=result.split('\n',1)
            if first is None:first=header;print(first,file=w)
            assert first==header
            w.write(rows);w.flush()
            print('%.2f'%(time.monotonic()-start),n,s['cond'],s['misses'],s['charge'],flush=True)
    tmp.replace(here/out)
if __name__=='__main__':main()
