from build_ledger import D,W,root,prepare
from run import getcases
import hashlib,subprocess,csv,os,argparse
from concurrent.futures import ThreadPoolExecutor
def read(p):
    with p.open()as f:return list(csv.DictReader(f))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inputs(extra):
    for panel in ['pilot','transfer']:
        if (panel=='transfer')!=extra:continue
        known={r['trace']:r for r in read(root/'stability'/(panel+'_64_0_controls.csv'))}
        for name,p,skip in getcases():
            if name in known:yield name,p,skip,known[name]
def main():
    q=argparse.ArgumentParser()
    q.add_argument('--extra',action='store_true')
    q.add_argument('--jobs',type=int,default=1)
    a=q.parse_args()
    exe=prepare()
    def trial(data):
        name,p,skip,k=data
        inp=W/(name+'.input');resp=W/(name+'.out')
        ev=W/(name+'.events');hits=W/(name+'.hits')
        subprocess.run([exe,'convert',p,inp],check=True)
        output=subprocess.check_output([exe,'run',inp,resp,'64','0','0',str(skip),'0',str(skip)],env=dict(os.environ,EVENTS=str(ev),HITS=str(hits)),text=True)
        count,errors,_,calls,*_=map(int,output.strip().splitlines()[-1].split(','))
        assert digest(resp)==k['response_sha']
        assert [count,errors,calls]==list(map(int,[k['conditions'],k['misses'],k['draws']]))
        assert ev.stat().st_size==80*int(k['events']) and hits.stat().st_size%12==0
        inp.unlink();resp.unlink()
        return name,skip,count,errors,calls,int(k['events']),hits.stat().st_size//12,digest(ev),digest(hits)
    with (D/('extra.csv'if a.extra else 'pilot.csv')).open('w')as f, ThreadPoolExecutor(a.jobs)as pool:
        print('trace,skip,conditions,errors,calls,events,hits,event_sha,hit_sha',file=f)
        for row in pool.map(trial,inputs(a.extra)):
            print(*row,sep=',',file=f,flush=True);print(*row[:4],flush=True)
if __name__=='__main__':main()
