"""Fixed-assignment, oracle-direction interventions. Never use these as deployable gains."""
from pathlib import Path
import csv,os,lzma,json,sys,gzip,hashlib,subprocess,struct
from concurrent.futures import ThreadPoolExecutor
d=Path(__file__).resolve().parent
src,work,labels,early,late=map(lambda s:Path(s).resolve(),sys.argv[1:])
work.mkdir()
with subprocess.Popen(['git','-C',src,'archive','607496629452740887dc1b90a46834cc90dda1e0'],stdout=subprocess.PIPE) as p:
    subprocess.run(['tar','xf','-'],cwd=work,stdin=p.stdout,check=True)
    assert p.wait()==0
p=work/'lib/bp.cc'
s=p.read_text()
key='      misp = (pred_taken != taken);'
assert s.count(key)==1
s=s.replace(key,key+r"""
      static FILE *jobs=fopen(getenv("SCHEDULE"),"rb");
      static unsigned policy=atoi(getenv("ROUTE"));
      static unsigned n=0, hits=0, fixed=0;
      uint64_t x[4];
      assert(jobs && fread(x,sizeof x,1,jobs)==1 && x[0]==seq_no && x[1]==pc);
      assert(x[3]==taken);
      if(policy==0)assert((x[2]>>2)==pred_taken);
      if(x[2]&policy){
          ++hits;
          if(misp){++fixed;pred_taken=taken;misp=false;}
      }
      if(++n==unsigned(atoi(getenv("TOTAL")))){
          assert(fgetc(jobs)==EOF);
          fprintf(stderr,"FILTER %u %u %u %u\n",policy,n,hits,fixed);
      }""")
p.write_text(s)
with (work/'build.log').open('wb') as f:
    subprocess.run(['make','-C','lib','-j2'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['c++','-std=c++17','-O3','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','test'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
blocks=json.loads(lzma.decompress((d/'blocks.json.xz').read_bytes()))
jobs=[]
for m in csv.DictReader((d.parent/'teacher/inputs.csv').open()):
    k,g=m['window'],m['category']
    name=k+'_'+g
    manifest='cbp-time/windows.csv' if k=='a' else 'cbp-later/inputs.csv'
    info=next(r for r in csv.DictReader((d.parents[1]/manifest).open()) if r['group']==g)
    path=(early if k=='a' else late)/(g+'.gz')
    assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==info['record_sha256']
    z=(labels/name/'labels.bin').read_bytes()
    assert hashlib.sha256(z).hexdigest()==m['sha256']
    order={p:i for i,p in enumerate(sorted({r[1] for r in struct.iter_unpack('<6Q',z)}))}
    out=bytearray()
    for i,(seq,pc,t,ex,p,y) in enumerate(struct.iter_unpack('<6Q',z)):
        j=i-int(m['warm'])
        flags=0
        if j>=0:
            if j%4096==0:
                tab=blocks[name][2][j//4096]
                plans={b:{r[0] for r in sorted((r for r in tab if r[b]),key=lambda r:(-r[b],r[0]))[:16]} for b in [1,2]}
                tokens={1:512,2:512}
            for b in [1,2]:
                if tokens[b] and order[pc] in plans[b]:
                    flags|=b
                    tokens[b]-=1
        out.extend(struct.pack('<4Q',seq,pc,flags+4*p,y))
    dst=work/(name+'.schedule')
    dst.write_bytes(out)
    for policy in range(3):jobs.append((name,path,policy,dst,len(z)//48))
def run(job):
    name,path,policy,dst,n=job
    loc=work/(name+'_'+str(policy))
    loc.mkdir()
    with (loc/'sim.log').open('wb') as f:
        subprocess.run([work/'test','-E','400000',path],cwd=loc,stdout=f,stderr=subprocess.STDOUT,check=True,
                       env=dict(os.environ,SCHEDULE=str(dst),ROUTE=str(policy),TOTAL=str(n)))
    print(loc.name,flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS','3'))) as pool:list(pool.map(run,jobs))
