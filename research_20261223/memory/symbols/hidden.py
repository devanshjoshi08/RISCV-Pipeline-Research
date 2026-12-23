from pathlib import Path
import os,subprocess,sys
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from run import traces
for kind in ['pairs','loadpairs']:
 src=(here/'symbols'/(kind+'.cpp')).read_text()
 needle='     require(rd.next(a),"short");'
 assert src.count(needle)==1
 src=src.replace(needle,needle+'''
     if(getenv("USER_ONLY")&&(a.pc>>63)){
        memory.clear();
        for(auto& x:valid)x=false;
        valid[65]=true;
        continue;
     }
     int size=0;u64 ea=0;
     if(!a.nout&&a.type==0&&a.nin==1&&valid[a.src[0]]&&reg[a.src[0]]%64==0){
       bool region=a.pc==0xffffd48a9000ULL&&a.src[0]==3;
       bool kernel=(a.pc==0xffff0000085ba75cULL||a.pc==0xffff800010567134ULL||a.pc==0xffff800008523d7cULL)&&a.src[0]==0;
       if(region||kernel){size=64;ea=reg[a.src[0]];}
     }
     if(!a.nout&&a.type==6&&a.nin==3&&a.src[1]==9&&a.src[2]==32&&valid[a.src[0]]&&valid[9]&&valid[32]&&
        ((a.pc==0xffff7fc54480ULL&&a.src[0]==23)||(a.pc==0xffff7fc54484ULL&&a.src[0]==10))){
         size=16;ea=reg[a.src[0]]+(reg[9]<<3);
     }
     if(size)for(u64 w=ea>>2;w<=(ea+size-1)>>2;w++)memory.erase(w);
''')
 src=src.replace('   for(int n=1;n<=end;n++){','   u64 expectedPC=0;for(int n=1;n<=end;n++){')
 src=src.replace('     if(getenv("USER_ONLY")','''     if(getenv("REDIRECT")&&expectedPC&&expectedPC!=a.pc){
        memory.clear();
        for(auto& x:valid)x=false;
        valid[65]=true;
     }
     expectedPC=a.branch()?a.target:a.pc+4;
     if(getenv("USER_ONLY")''')
 if kind=='pairs':
  src=src.replace('else for(auto p:{&total,&pcs[s.pc]}){','''else if(!reverse&&getenv("DETAIL"))
                     cerr<<file.substr(0,sep)<<","<<s.n<<","<<n<<","<<hex<<s.pc<<","<<a.pc<<","<<s.ea<<","<<a.ea<<","<<s.v0<<","<<s.v1<<","<<a.value[a.first()]<<dec<<","<<int(a.size)<<","<<direct<<endl;
               if(s.width>0)for(auto p:{&total,&pcs[s.pc]}){''')
 out=here/'.build'/('hidden'+kind+'.cpp');out.write_text(src)
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-Wall','-Wextra','-Wpedantic','-O3','-I'+str(here/'symbols'),out,'-lz','-o',out.with_suffix('')],check=True)
 with open(Path(sys.argv[1])/(('user.' if 'USER_ONLY' in os.environ else 'redirect.' if 'REDIRECT' in os.environ else 'hidden.')+kind+'.csv'),'w')as w:
  subprocess.run([out.with_suffix(''),*traces(['first','fresh','adj'])],stdout=w,check=True,env=dict(os.environ,DETAIL='1'))
