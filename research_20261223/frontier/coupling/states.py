from pathlib import Path
import subprocess,sys,os
os.environ['VECLIB_MAXIMUM_THREADS']='1'
src=Path('../select/tree.cc').read_text().split(' void partial()')[0]+'};\n'
src=src.replace('struct Node {','void roundBF(F& f){for(float& x:f)x=narrow(x);}\nstruct Node {')
for a,b in [('auto q=project','roundBF(z);auto q=project'),('rotate(k,base,K);','rotate(k,base,K);roundBF(q);roundBF(k);roundBF(v);'),('auto o=project','roundBF(out);auto o=project'),('auto g=project','roundBF(z);auto g=project'),('auto down=project','roundBF(g);auto down=project')]:
 assert src.count(a)==1;src=src.replace(a,b)
code=Path('../reserve/family.inc').read_text()
src+=code[code.index('struct Context'):code.index('struct Proposal')]+code[code.index('int main(){'):code.index(' cout<<setprecision')]+'''
 ofstream out(string("../coupling/work/")+(D==960?"smol360":D==576?"smol":"qwen")+".h",ios::binary);
 auto put=[&](int32_t v){out.write((char*)&v,4);};assert(out);
 put(D);put(V);put(1536);put(NL);
'''+code[code.index(' for(int lo=0;'):code.index('    for(int i=0;i<probes.size();i+=64)')]+'''
    assert(probes.size()==256&&states.size()==3);
    for(auto& s:states)out.write((char*)s.data(),s.size()*4);
    assert(out);
 }
}
'''
src=src.replace('D==576?30:24','D==960?32:D==576?30:24').replace('D==576?','D!=896?')
d=Path('work');d.mkdir(exist_ok=True)
(d/'states.cc').write_text(src)
for model,inc in [('smol','../select'),('qwen','../select/cache/qbuild'),('smol360','work/360')]:
 if len(sys.argv)>1 and model not in sys.argv[1:]:continue
 subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-I'+inc,'work/states.cc','-framework','Accelerate','-o','work/states'],check=True)
 subprocess.run(['../coupling/work/states'],cwd='../select',check=True)
 print(model,flush=True)
