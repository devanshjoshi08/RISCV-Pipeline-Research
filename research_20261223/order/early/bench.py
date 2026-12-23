from two import *
from hashlib import sha256
from datetime import datetime,timezone
def cycle(m,tok,n,lanes,out):
    modes=['ar1','ar2','joined','serial','serial2','furthest']
    arms=[('ar1',4),('ar2',4),('ar2',32),('joined',8),('serial',8),('serial2',8),('furthest',8)]
    functions={s:create(m,n,s)for s in modes}
    print('prewarm',n,datetime.now(timezone.utc),file=sys.stderr,flush=True)
    (x,w,u,e),_,_=case(tok,n,0,1351)
    for name,fn in functions.items():
        first,direct,wave=fn
        if name.startswith('ar'):
            for i in range(2):mx.eval(direct(x,mx.array(i,dtype=mx.int32),w,u))
        else:
            prev=first(x,w,u);mx.eval(prev)
            for j in range(2):
                prev=wave(*prev,w,u,e);mx.eval(prev)
    for lane in lanes:
        seed=457819;data=case(tok,n,lane,seed)
        rows=list(arms)
        random.Random(672593*n+91271*lane).shuffle(rows)
        tags={}
        for i,(s,b) in enumerate(rows):
            vals,k,ms=run(m,functions[s],s,data,b)
            signature=sha256(vals.tobytes()).hexdigest()
            if s in tags:assert tags[s]==(signature,k)
            tags[s]=(signature,k)
            out.writerow([n,lane,seed,i,s,b,data[1],data[2],k,ms,signature])
            sys.stdout.flush()
        assert tags['joined']==tags['serial2']
        print('done',n,lane,datetime.now(timezone.utc),file=sys.stderr,flush=True)
def main():
    assert os.getenv('MLX_ENABLE_TF32')=='0'
    mx.set_cache_limit(320*1024*1024)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    model=Denoiser(True)
    out=csv.writer(sys.stdout);out.writerow(['n','lane','seed','order','method','dispatch','natural','tail','passes','ms','sha'])
    for n in [64,128]:cycle(model,tok,n,[0,2,4,5,6,7],out)
if __name__=='__main__':main()
