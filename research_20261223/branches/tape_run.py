"""Fixed rank vs burst offset vs bit and select-on-position over frozen earlier episodes."""
import pulse_run as p,sys
from pathlib import Path
from metadata import one
import pulse_pip
modes='position identity local pulse tape shuffled self reversed align rank select sample mixed'.split()
def alter():
 s=p.alter_orig()
 def span(start,stop,value):
   nonlocal s
   a=s.index(start);b=s.index(stop,a+len(start));s=s[:a]+value+s[b:]
 s=one(s,'constexpr int S=6','constexpr int S=4')
 s=one(s,'int last=0,before=0;','int last=0,before=0;u64 hist=0;')
 s=one(s,'b.before=b.last;', 'b.hist=b.outcomes;b.before=b.last;')
 span('       bool duplicate=false;','       b.pulses[n++]','')
 span('    for(int m=0;m<SIZE;m++){\n       for(int i=0;i<S;i++){','    assert(idx==P+SIZE*W);',r'''    int q=s.pos;
    auto mask=[](int n){return n<=0?u64(0):n>=64?~u64(0):(u64(1)<<n)-1;};
    auto window=[](u64 x,int k){return k<0||k>=64?8:int((k?(x>>(k-1)):(x<<1))&7);};
    auto select=[](u64 x,int r){
        if(r<0||r>=64||r>=popcount(x))return -1;
        while(r--)x&=x-1;
        return countr_zero(x);
    };
    auto tape=[&](u64 id,int n,u64 bits,int start,int dir){
       u64 x=bits&mask(n);
       auto k=[&](int r){int p=dir?r:n-1-r;return r<0||p<0||p>=n?-1:p;};
       auto v=[&](int r){return window(x,k(r));};
       add(id^scramble(v(start)));add(id^scramble(v(start)+32*last));
       add(id^scramble(v(start-1)*16+v(start+1)));add(id^scramble(v(start)*4+(b.outcomes&3)));
    };
    for(int m=0;m<SIZE;m++){
       for(int i=0;i<S;i++){
          auto u=b.pulses[i];
          int n=min(64,u.count);
          if(m==0||m==2)u={};
          if(m==1)u.count=0;
          if(m==2){int v[S]={b.run,b.last,b.last+b.last-b.before,b.gap};u.count=v[i];}
          int rel=q-u.count;
          if(m<=3){
             add(u.id^scramble(rel));add(u.id^scramble(rel*2+last));
             add(u.id^scramble(balance-u.count));add(u.id^scramble(rel*4+(b.outcomes&3)));
             continue;
          }
          u64 x=u.mask&mask(n);
          int prop=popcount(x);
          int head=popcount(x&~mask(n-q)),tail=popcount(x&mask(q));
          int off=b.pulses[(i+1)%S].count;
          if(m==4)tape(u.id,n,x,q,0);
          if(m==5){
             int j=n?int(scramble(u.id^k)%n):0;
             tape(u.id,n,(x>>j)|(j?(x<<(n-j)):0),q,0);
          }
          if(m==6){
             int v[S]={q,q-1,q+1,balance};tape(0,min(64,b.last),b.hist,v[i],0);
          }
          if(m==7)tape(u.id,n,x,q,1);
          if(m==8)tape(u.id,n,x,q-off,0);
          if(m==9){
             for(int a:{q-prop,q-n+prop,head,tail})add(u.id^scramble(a));
          }
          if(m==10){
             int a=select(x,prop-1-q),z=select(mask(n)^x,n-prop-1-q);
             int y=select(x,prop-q),v=select(mask(n)^x,n-prop-q);
             for(int t:{a<0?-1:n-1-a,z<0?-1:n-1-z,a<0?-1:y-a,z<0?-1:v-z})add(u.id^scramble(t));
          }
          if(m==11){
             for(int t:{q,q-off,balance,balance-off}){
                int a=select(x,prop-1-t),z=select(x,prop-t);
                add(u.id^scramble(a<0?0:(z-a)*16+window(x,a)));
             }
          }
          if(m==12){
             int a=select(x,prop-1-q);
             for(int t:{rel,window(x,n-1-q),q-prop,a<0?-1:n-1-a})add(u.id^scramble(t));
          }
       }
    }
''')
 return s
p.alter_orig=p.alter
p.alter=alter
p.modes=modes
p.build_orig=p.build
def build():
 return p.build_orig()
def main():
 # Preserve pulse binaries by changing the generated build subdir only.
 import inspect
 tmp=inspect.getsource(p.build_orig).replace("temp/pulse","temp/tape")
 exec(tmp,p.__dict__)
 src=inspect.getsource(p.main).replace("temp/pulse","temp/tape").replace("'pulse_'","'tape_'")
 src=src.replace("if not args.extended and args.gap==64:assert records[4]==reference[name],(records[4],reference[name])","assert all(r['rule']==k for k,r in zip(modes,records))")
 exec(src,p.__dict__)
 if '--pip' in sys.argv:pulse_pip.run('tape_pip',modes,alter)
 else:p.main()
if __name__=='__main__':main()
