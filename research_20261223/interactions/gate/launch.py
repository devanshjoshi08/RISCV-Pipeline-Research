from pathlib import Path
import os,subprocess,sys
here=Path(__file__).resolve().parent
root=here.parents[1]/'frontier/select'
d=here/'.tmp';d.mkdir(exist_ok=True)
def launch(variant,name):
    base=root if name=='smol' else root/'cache/qbuild'
    src=(base/'forward.cc').read_text()
    assert src.count('    ofstream f(')==1
    src=src.split('    ofstream f(')[0]+'''    ifstream f("cache/'''+('q.'if name=='qwen'else '')+'''hidden.f32",ios::binary);
    F gold(x.size());assert(f.read((char*)gold.data(),gold.size()*4));
    assert(gold==x);
}
'''
    needle='        for(int i=0;i<n*M;i++)gate[i]='
    assert src.count(needle)==1
    src=src.replace(needle,'        probe(l,in,y,gate,up,m.read(tag+"mlp.up_proj",D*M));\n'+needle)
    src=src.replace('#include "proj.hh"','#include "proj.hh"\n#include "'+variant+'.hh"')
    p=d/(variant+'_'+name+'.cc')
    p.write_text(src)
    exe=p.with_suffix('')
    subprocess.run(['clang++','-std=c++20','-O3','-ffp-contract=off','-I'+str(base),'-I'+str(here),p,'-framework','Accelerate','-o',exe],check=True)
    out=here/(variant+'_'+name+'.csv')
    tmp=out.with_suffix('.tmp')
    with tmp.open('w') as f:subprocess.run([exe],cwd=root,env=dict(os.environ,VECLIB_MAXIMUM_THREADS='1'),stdout=f,check=True)
    tmp.replace(out)
    print(out,flush=True)
if __name__=='__main__':
    for name in sys.argv[2:] or ['smol','qwen']:launch(sys.argv[1],name)
