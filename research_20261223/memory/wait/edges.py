from pathlib import Path
import subprocess,hashlib,sys,os,re,random
src=Path('../audit/m5_wait.S').read_bytes()
assert hashlib.sha256(src).hexdigest()=='77b66b9d20fa8c6eddcd8af33b1c633da26d5df71e133a4f05f16e3d7e6a51c6'
def elfname(bit):return Path('.build')/('edge'+str(bit))
def assemble():
   body=Path('wait/receipt.cc').read_text()
   body=body.replace('{0,63,64}', '{0,32,63,64}').replace('m:{0,1}', 'm:{1}').replace('d:{U(0),1ULL<<32,U(1)}','d:{U(0)}')
   cc=Path('.build/edge.cc')
   cc.write_text(body)
   cxx=os.getenv('CXX','c++')
   subprocess.run([cxx,'-std=c++20','-O3',cc,'-c','-o',cc.with_suffix('.o')],check=True)
   layout=None
   for bit in range(8):
      a=src.decode().replace('.p2align 5','    mov x9,x3\n.p2align 5').replace('    add x3,x3,#1','    add x3,x3,#1\n    add x9,x9,#1')
      for flag,orig,repl in [(1,'str x3,','str x9,'),(2,'add x12,x3,x2','add x12,x9,x2'),(4,'mov w11,w3','mov w11,w9')]:
         assert a.count(orig)==1
         if bit&flag:a=a.replace(orig,repl)
      out=elfname(bit);asm=out.with_suffix('.S')
      asm.write_text(a)
      subprocess.run([cxx,cc.with_suffix('.o'),asm,'-o',out],check=True)
      text=subprocess.check_output(['nm','-n',out],text=True)
      p=re.findall(r'^([0-9a-f]+) T _alias_wait(\d+)$',text,flags=re.M)
      assert len(p)==20
      if layout is None:layout=p
      assert layout==p
   print(layout[0],layout[-1])
def collect(out,seed):
   order=list(range(8));random.Random(seed).shuffle(order)
   print('order',*order,flush=True)
   for bit in order:
      dest=out/f'm5_edge{bit}'
      with dest.with_suffix('.csv').open('w') as f:subprocess.run([elfname(bit),str(seed)],stdout=f,check=True)
      with dest.with_suffix('.txt').open('w') as f:subprocess.run([sys.executable,'-B','wait/check.py',dest.with_suffix('.csv')],stdout=f,check=True)
if __name__=='__main__':
   if sys.argv[1]=='build':assemble()
   else:collect(Path(sys.argv[1]),int(sys.argv[2]))
