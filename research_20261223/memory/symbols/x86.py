from pathlib import Path
import os,subprocess,sys
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from v2 import files
src=(here/'v2haz.cpp').read_text()
def replace(key,new):
 global src
 assert src.count(key)==1,key
 src=src.replace(key,new)
replace('F(solo_miss)','F(solo_miss) F(cycles) F(bypass) F(extra) F(nonsp) F(extn) F(unique) F(scalar)')
replace('u8 val[64];','u8 val[64];int sym[4]{},root[4]{};')
replace('    int setup;','''    int setup,mode=0,start=0;
    int tag[256]{},root[256]{};
    static int token(int value,int r){return value?value:-r;}
    static bool liveG(int r){return r>=3&&r<=18;}
    bool symbol(const V2&a,const Store&s,bool affine)const{
       for(int j=0;j<4;j++){
          int r=a.src[j];if(!liveG(r)) continue;
          int value=affine?token(root[r],r):token(tag[r],r);
          for(int k=0;k<4;k++)if(value==(affine?s.root[k]:s.sym[k]))return true;
       }
       return false;
    }''')
replace('int done=ready+(a.type?3:1);','int fast=1<<29;int done=ready+(a.type?3:1);')
replace('s.raw_solo+=dep && actual->solo;', '''
              bool scalar=aligned&&plain&&width<=8&&actual->size<=8&&!actual->branch&&!actual->rmw;
              bool allow=scalar||((mode==5||mode==6)&&aligned&&plain);
              bool shared=allow&&symbol(a,*actual,false);
              bool affine=allow&&symbol(a,*actual,true);
              bool extra=allow&&!okay;
              bool use=allow&&mode&&(okay||mode==4||mode==6||((mode==2||mode==3)&&shared)||(mode==3&&affine));
              if(use){
                 fast=min(done,max(dec+1,all_data));
                 s.bypass++;s.extra+=extra;s.nonsp+=extra&&!stack;s.extn+=extra&&affine&&!shared;
                 s.unique+=extra&&!affine;s.scalar+=scalar;
              }
              s.raw_solo+=dep && actual->solo;''')
replace('memcpy(s.val,a.sval[0],s.size);','''memcpy(s.val,a.sval[0],s.size);
            for(int j=0;j<4;j++){
                int regid=a.src[j];if(!liveG(regid))continue;
                s.sym[j]=token(tag[regid],regid);
                s.root[j]=token(root[regid],regid);
            }''')
replace('for(auto d:a.dst) if(d && d!=26)reg[d]=done;','''int one=0,source=0;
        for(int r:a.src)if(liveG(r)){one++;source=r;}
        int rename=(one==1&&!store&&!load&&!a.br)?token(root[source],source):0;
        for(int d:a.dst) if(d&&d!=26){
           reg[d]=min(fast,done);
           if(!liveG(d))continue;
           if(d==6&&(load||store||a.br))continue;
           root[d]=rename?rename:n*256+d;
           tag[d]=n*256+d;
        }
        if(n==skip)start=retire;
        for(auto& pol:policies)pol->total.cycles=retire-start;''')
replace('for(int k=0;k<8;k++) if(setups&(1<<k))sims.push_back(make_unique<Machine>(k,arms));','''for(int k=0;k<8;k++)if(setups&(1<<k))for(int m=0;m<7;m++)if(arms&(1<<m)){
         auto mp=make_unique<Machine>(k,2);mp->mode=m;sims.push_back(std::move(mp));
       }''')
replace('p->which==0?"all":p->which==1?"eligible":"stall"','to_string(b->mode)')
out=here/'.build/xsymbol.cpp';out.write_text(src)
home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
subprocess.run([os.environ.get('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-Wpedantic','-I'+str(here),'-I'+home+'/include','-L'+home+'/lib',out,'-lzstd','-lz','-o',out.with_suffix('')],check=True)
f='spec26_prefix.csv' if sys.argv[1]=='first' else 'spec26_phase2.csv'
subprocess.run([out.with_suffix(''),*sys.argv[2:6],*files(f,'--verify'in sys.argv)],check=True)
