"""Test frozen SPEC constraints against graph traces. No graph clauses are used."""
from run import D,W,R,inputs,sha,csv,subprocess,os,sys,hashlib,lzma,gzip
from infer import low,high,word,dword
S=W/'transfer'
def compile_cc(src,target):
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-Wall','-Wextra','-O3',src,'-o',target],check=True)
def tools():
    S.mkdir(exist_ok=True,parents=True)
    compile_cc(D/'diff.cc',S/'compare')
    code=(R/'correction/map.cc').read_text()
    for a in csv.DictReader((D/'summary.csv').open()):
        if a['scope']!='spec' or a['classes']!='1':continue
        mode={'0':'local','4':'deep'}[a['depth']]
        data={int(s.split('=')[0]):int(s.split('=')[1])for s in a['assignments'].split()}
        body='void layout(){\n    for(int i=0;i<256;i++)mapid[i]={i,8,0};\n'
        for i,r in sorted(data.items()):
            w=1 if i in low|high else 2 if i in word else 4
            assert i in low|high|word|dword and 3<=r<=18
            body+='    mapid[%d]={%d,%d,%d};\n'%(i,r,w,int(i in high))
        s=code[:code.index('void layout(){')]+body+'}\n'+code[code.index('bool gpr('):]
        (S/(mode+'.cc')).write_text(s)
        compile_cc(S/(mode+'.cc'),S/mode)
        got={int(k):int(r)for k,r,*_ in (z.split(',')for z in subprocess.check_output([S/mode],text=True).splitlines())if int(k)>18}
        assert data==got
    compile_cc(R/'correction/map.cc',S/'truth')
def run():
    tools()
    known={(r['case'],r['mode']):r['trace_sha']for r in csv.DictReader((R/'valid/graphs.csv').open())}
    num=1008192
    with (D/'transfer.csv').open('w')as out:
        print('name,method,raw_sha,truth_sha,remap_sha,prior,n,changed,exact,partial,spurious,edge_changed,edge_exact,new,add,old,drop,extra,lost',file=out)
        for g,name,path,h in inputs():
            if g!='graph':continue
            assert sha(path)==h
            with (lzma.open if '.xz'in path.suffix else gzip.open)(path,'rb')as src:buf=src.read(num*64)
            assert len(buf)==num*64
            rawsha=hashlib.sha256(buf).hexdigest()
            for mode in ('truth','local','deep'):
                st=subprocess.check_output([S/mode,S,',byte,'],input=buf).decode().strip().split(',')
                assert int(st[1])==num and int(st[7])==0
                result=S/(mode+'.trace');(S/'byte.trace').replace(result)
                digest=sha(result)
                if mode=='truth':
                    truth=digest;prior=(name,'raw')in known
                    if prior:assert rawsha==known[name,'raw']and truth==known[name,'byte'],name
                else:
                    row=subprocess.check_output([S/'compare',S/'truth.trace',result],input=buf).decode().strip()
                    print(name,mode,rawsha,truth,digest,int(prior),row,sep=',',file=out,flush=True)
                    print(name,mode,digest==truth,row,flush=True)
if __name__=='__main__':run()
