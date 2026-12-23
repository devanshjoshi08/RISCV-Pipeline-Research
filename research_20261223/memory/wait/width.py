from pathlib import Path
import subprocess,hashlib,sys,os
src=Path('../audit/m5_wait.S').read_bytes()
assert hashlib.sha256(src).hexdigest()=='77b66b9d20fa8c6eddcd8af33b1c633da26d5df71e133a4f05f16e3d7e6a51c6'
first=int(os.getenv('FIRST','8'))
for l,s in ([(4,8),(8,4),(4,4)] if first==8 else [(4,4),(4,8),(8,4),(8,8)]):
   name=f'm5_{l}_{s}' if first==8 else f'm5_{first}_{l}_{s}'
   a=src.decode()
   if first==4:a=a.replace('str x3,','str w3,')
   if l==4:a=a.replace('ldr x3,','ldr w3,')
   if s==4:a=a.replace('str x12,','str w12,')
   b=Path('wait/receipt.cc').read_text().replace('U x=init,other=0;', 'U x=init,other=0,saved=0;')
   old='if((z&0xffff)<cut){x+=d;hits++;}else other=x+d;'
   new=f'''saved={first}==8?x:((saved&0xffffffff00000000ULL)|B(x));
             U& dest=(z&0xffff)<cut?saved:other;
             if((z&0xffff)<cut)hits++;
             dest={s}==8?x+d:((dest&0xffffffff00000000ULL)|B(x+d));
             x={l}==8?saved:B(saved);'''
   assert old in b
   b=b.replace(old,new).replace('buf[0]==x','buf[0]==saved')
   loc=Path('.build')/name;asm=loc.with_suffix('.S');cc=loc.with_suffix('.cc')
   asm.write_text(a);cc.write_text(b)
   subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',cc,asm,'-o',loc],check=True)
   out=Path(sys.argv[1])/name
   with out.with_suffix('.csv').open('w') as f:subprocess.run([loc,'537241'],stdout=f,check=True)
   with out.with_suffix('.txt').open('w') as f:subprocess.run([sys.executable,'-B','wait/check.py',out.with_suffix('.csv')],stdout=f,check=True)
