"""Augment the unchanged lookup/counting code with a time-indexed event export."""
import sys,os,csv,re,subprocess,hashlib,tarfile,io,lzma
from pathlib import Path
src=Path('../load/reuse.cc').read_text()
assert hashlib.sha256(src.encode()).hexdigest()=='b7e88e4b6be5e4cd0579eebe3c56e3922022ca8b88e4239ef8185d4e86e099c7'
def add(old,rep):
    global src
    assert src.count(old)==1
    src=src.replace(old,rep)
add('struct Test {','struct Test {\n    U witness=0;')
add('fix+=a.miss&&valid;', 'if(a.miss&&valid)witness=prev.idx;fix+=a.miss&&valid;')
add('assert(argc==2);','''assert(argc==4);
    FILE *f=fopen(argv[2],"rb"),*out=fopen(argv[3],"w");assert(f&&out);
    struct T{U n,rn,ag,addr,sel,wb,ex,err,ret,a,b;};
    T wr[32]{};
    static U retires[5000001]{};''')
add('Load result{};', '''Load result{};
        T z{};
        if(e.rd||op==99){
            assert(fread(&z,sizeof(z),1,f)==1&&z.n==n&&z.rn<=z.ret);
            if(op==99)assert(z.err==miss&&z.ex<z.ret);
            retires[n]=z.ret;
        }''')
add('result=Load{n,e.pc,addr,len};','result=Load{n,e.pc,addr,len};if(e.rd)assert(addr==z.addr);')
add('for(auto& t:tests)t.take(sample,fun,last[os]<l.idx);','''for(auto& t:tests){t.witness=0;t.take(sample,fun,last[os]<l.idx);}
                T r=wr[src];assert(r.n==l.idx&&r.ag&&r.sel+1==r.wb&&r.wb<=z.ex);
                if(miss){
                  fprintf(out,"%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u",n,e.pc,r.n,l.pc,r.ag,r.sel,r.wb,r.ret,z.rn,wr[os].wb,z.ex,z.ret);
                  for(U mode:{3,6,8,11}){
                    U prev=tests[mode].witness;
                    assert(!prev||retires[prev]);
                    fprintf(out,",%u,%u",prev,retires[prev]);
                  }
                  fprintf(out,"\\n");
                }''')
add('v[e.rd]=e.v;', 'wr[e.rd]=z;v[e.rd]=e.v;')
add('assert(feof(stdin)&&w==EOF);','assert(feof(stdin)&&w==EOF&&fgetc(f)==EOF);')
work=Path(sys.argv[1]).resolve()
inputs=Path(sys.argv[2])
(work/'join.cpp').write_text(src)
subprocess.run(['c++','-O2','-std=c++17',work/'join.cpp','-o',work/'join'],check=True,env=dict(os.environ,TMPDIR=str(work)))
meta={r['program']:r for r in csv.DictReader(open('../../tc/cross/apps/manifest.csv'))}
with tarfile.open('../load/captures.tar.xz','r:xz') as t:
    logs={f.name:t.extractfile(f).read() for f in t}
with lzma.open('events.csv.xz','wt',preset=3) as out:
    print('program,n,pc,load,load_pc,ag,sel,wb,load_ret,rn,other,ex,ret,full,full_ret,direct128lag64,direct128lag64_ret,value,value_ret,value128lag64,value128lag64_ret',file=out)
    for p in ['smaz','quadsort','tinyregex']:
        data=logs[p+'.log']
        assert re.sub(rb'^MISS .*\n',b'',data,flags=re.M)==(work/(p+'.log')).read_bytes()
        ms=re.findall(rb'^MISS (\d+) (\d+) (\d+)$',data,re.M)
        (work/'miss').write_bytes(b''.join(a+b' '+b+b'\n' for a,b,c in ms))
        for ext in ['trace','hex']:
            assert hashlib.sha256((inputs/(p+'.'+ext)).read_bytes()).hexdigest()==meta[p][ext+'_sha256']
        with open(inputs/(p+'.trace'),'rb') as f:
            subprocess.run([work/'join',work/'miss',work/(p+'.bin'),work/'events'],check=True,stdin=f,stdout=subprocess.DEVNULL)
        for line in open(work/'events'):
            out.write(p+','+line)
        print(p,'OK')
