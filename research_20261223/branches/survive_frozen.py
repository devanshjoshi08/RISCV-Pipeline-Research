"""B30. Immediate oracle corrections on the existing DPC4 GTrace trajectory, site chosen after observing category lift."""
from pathlib import Path
import csv,os,hashlib,subprocess,json,struct,mmap,tempfile,sys
def sha(p):
 with p.open('rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
P=Path(__file__).resolve().parent
W=P.parent/'scratch/eligible'
E=W/'phase/driver'
B=struct.Struct('<3Q4I8B')
A=struct.Struct('<Q8B6Q')
PC=0x1d92c8ea
def proposals(tape,data):
 last=0;d={k:[]for k in ('base','ideal','aged','fresh','lag','sham')}
 seen=set()
 for j,v in enumerate(B.iter_unpack(tape)):
    p,t,dest,m,f,x,s,y,q,forced,pre,act,w,h,r=v
    if p==PC:
       l=A.unpack_from(data,(m-1)*64)
       assert l[0]==PC-4 and l[11] and l[3]==25
       ea=l[11]
       if 2000000<=m<3500000 and not forced and dest:
         for k,b in [('ideal',q!=y),('aged',q and x>f+96>=last),('fresh',q and ea not in seen),('lag',q and x>max(last,f)+32)]:
            if b:d[k].append((j,m))
       seen.add(ea)
    last=max(last,x)
 return d
def main(profile,phases,outname):
 r=next(q for q in csv.DictReader(open('../eligible/later.csv'))if q['case']=='whiskey'and int(q['mode'])==4)
 t=W/'gtrace_last_whiskey_3508192.trace';b=W/'later/whiskey_4.bp'
 assert sha(t)==r['trace_sha']and sha(b)==r['bp_sha']
 tape=b.read_bytes()
 with t.open('rb')as src,mmap.mmap(src.fileno(),0,access=mmap.ACCESS_READ)as data:
    proposals_by=proposals(tape,data)
 with tempfile.TemporaryDirectory(dir=P/'temp')as wd,open(outname,'w')as out:
    wd=Path(wd);g=lambda suf:wd/('trial.'+suf)
    print('policy,phase,n,inst,cycles,miss,block,site_block,site_err,llc,tail,roi_sha,block_sha,exe_sha',file=out)
    for k in profile:
       q=bytearray(tape)
       for j,m in proposals_by[k]:q[j*48+41]^=1
       g('bp').write_bytes(q)
       digest=sha(g('bp'))
       for ph in phases:
          env=dict(os.environ,PH_EIGHTHS=str(ph),PH_INPUT=str(g('bp')),PH_OUTPUT=str(g('txt')),PAIR_LOG=str(g('hit')))
          for z in ['PAIR_PRF','PAIR_EARLY']:env.pop(z,None)
          with g('log').open('w')as log:
             subprocess.run([E,'--hide-heartbeat','-w','2000000','-i','1500000','--json',g('json'),t],cwd=wd,env=env,stdout=log,stderr=log,check=True)
          assert 'Simulation complete CPU 0'in g('log').read_text()
          roi=json.loads(g('json').read_text())[0]['roi'];c=roi['cores'][0]
          h=hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()
          s=sha(g('hit'))
          if k=='base'and ph==0:assert h==r['roi_sha']and s==r['block_sha']
          issued,tail=map(int,g('txt').read_text().split(','))
          op=list(struct.iter_unpack('<QQ4I',g('hit').read_bytes()))
          site=[x[4]-x[2]for x in op if x[1]==PC]
          cells=[k,ph,len(proposals_by[k]),c['instructions'],c['cycles'],sum(c['mispredict'].values()),sum(x[4]-x[2]for x in op),sum(site),len(site),roi['LLC']['LOAD']['miss'][0],tail,h,s,sha(E)]
          print(*cells,sep=',',file=out,flush=True);print(*cells[:11],flush=True)
if __name__=='__main__':main(['base','ideal','aged','fresh','lag'],[0],'survive_frozen.csv')
