"""Offline feasibility exposure. Charge projection and traversal but grant sparse decisions free."""
from pathlib import Path
import csv,spare
for m in ('smol','qwen'):
 for w,n in [(2,63),(4,85)]:
  tag=f'{m}_late_{w}'
  r=bytearray(16*16*5*n)
  for s,d,scope,guard,a,c in csv.reader(open(f'cache/{tag}.mask')):
   if scope=='0'or guard=='0':continue
   offset=((int(s)*16+int(d))*5+2*(int(scope)-1))*n
   r[offset:offset+n*2]=bytes(map(int,a+c))
  for q in csv.DictReader(open(f'../../audit/reject_{tag}_paths.csv')):
   s,d,k=[int(q[z])for z in ('request','draw','node')]
   r[((s*16+d)*5+4)*n+k]=1
  Path(f'cache/{tag}.bin').write_bytes(r)
s=Path('cache/spare.mm').read_text()
a=s.index(' RunResult run(');b=s.index('    vector<int> roots(',a)
s=s[:a]+''' vector<char> bits;
 void load(){
   ifstream f("cache/"+string(D==576?"smol":"qwen")+"_late_"+to_string(w)+".bin",ios::binary);
   bits.resize(16*16*5*c.N);assert(f.read(bits.data(),bits.size()));
 }
 RunResult run(int mode,int draw){
    vector<char> active(c.R,true);
    int mask=mode<8?-1:mode<13?mode-8:mode-13;
    if(mask>=0)for(int t=0;t<c.B;t++){
       int start=((sid[t]*16+draw)*5+mask)*c.N;
       copy_n(bits.begin()+start,c.N,active.begin()+t*c.N);
    }
    auto start=Clock::now();RunResult result;Stats& r=result.st;
'''+s[b:]
s=s.replace('if(mode>=4){','if(mode<8||mode>=13){').replace('}else if(mode==0||mode==2){','}else if(mode>=8){')
s=s.replace('assert(mode!=0&&mode!=2);','assert(mode<8||mode>=13);')
s=s.replace('for(int B:{4,1})','for(int B:{4})').replace('if(!s)for(int v:{2,4,5,6,7})r.run(v,15);','r.load();if(!s)for(int v:{4,5,10})r.run(v,15);')
s=s.replace('int policy[]={2,4,5,6,7};for(int arm=0;arm<5;arm++)','int policy[]={4,5,7,8,9,10,11,12,13,14,15,16};for(int arm=0;arm<12;arm++)')
s=s.replace('int mode=policy[(arm+draw+s/B)%5];','int mode=policy[(arm+draw+s/B)%12];')
Path('cache/ceiling.mm').write_text(s)
