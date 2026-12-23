from pathlib import Path
import os,subprocess
here=Path(__file__).resolve().parents[1]
src=(here/'dag.cpp').read_text()
def replace(key,new):
 global src
 assert src.count(key)==1,key
 src=src.replace(key,new)
replace('struct Machine {','''#include "symbols/symbol.hh"
enum Choice { NEVER, PATH_ORACLE, DIRECT, STACK, LEARN, AFFINE, PERFECT, DPLUS, SPLUS, LPLUS, APLUS, GPRPLUS };
const char* names[]={"none","path_clean","direct","stack","learn","affine","all","direct+","stack+","learn+","affine+","gpr+"};
struct Machine {
    Symbols *sym=nullptr;int choice=0;''')
replace('F(bypass_dead)','F(bypass_dead) F(sym_hit) F(sym_gpr) F(sym_stack) F(sym_extra) F(sym_window) F(sym_unique)')
replace('if(mode==SMB_IDEAL || mode==BOTH_IDEAL || (mode==SMB_PATH_CLEAN && smb_ok))out=min(out,early);','''
             auto& ld=sym->at(n);auto& st=sym->at(raw->seq);
             int type=choice>=DPLUS?choice-DPLUS:choice-DIRECT;
             if(choice==GPRPLUS)type=3;
             bool direct=ld.match(st,0);
             bool match=choice>=DIRECT && (choice==PERFECT||ld.match(st,type));
             if(choice==GPRPLUS&&!(ld.gpr&&st.gpr))match=false;
             bool path=(choice==PATH_ORACLE||choice>=DPLUS)&&smb_ok;
             if(match||path)out=min(done,early);
             s.sym_hit+=match;
             s.sym_gpr+=match&&ld.gpr&&st.gpr;
             s.sym_stack+=match&&a.src[0]==31;
             s.sym_extra+=match&&!smb_ok;
             s.sym_window+=match&&!smb_ok&&n-raw->seq<=32;
             s.sym_unique+=match&&!smb_ok&&!direct;
''')
replace('for(int i=0;i<NUM_MODES;i++)if(options&(1<<i)) machines.push_back(make_unique<Machine>(Mode(i),setup));','''Symbols symbols;
    for(int i=0;i<=GPRPLUS;i++)if(options&(1<<i)){
        auto m=make_unique<Machine>(SMB_PATH_CLEAN,setup);
        m->sym=&symbols;m->choice=i;machines.push_back(std::move(m));
    }''')
replace('for(auto &m:machines)m->execute','symbols.step(n,a);for(auto &m:machines)m->execute')
replace('modes[m->mode]','names[m->choice]')
out=here/'.build/symbol.cpp';out.write_text(src)
subprocess.run([os.environ.get('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-Wpedantic','-I'+str(here),out,'-lz','-o',out.with_suffix('')],check=True)
