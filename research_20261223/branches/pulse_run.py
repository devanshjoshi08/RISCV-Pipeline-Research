from emission import fields,cases
from metadata import one,adjust,fresh,stage,ROOT
from pathlib import Path
import argparse,os,csv,subprocess
modes=['position','identity','same','count','pulse','blind','prior','withself','single','local']
def alter():
 s=Path('emission.hh').read_text()
 def span(start,stop,value):
    nonlocal s
    a=s.index(start);b=s.index(stop,a+len(start));s=s[:a]+value+s[b:]
 span('enum Expert','constexpr int S=',f'''constexpr int SIZE={len(modes)};
const char*label[]={{'''+','.join('"'+k+'"'for k in modes)+'''};
''')
 s=one(s,'Pulse pulses[S]{};','Pulse pulses[S]{},old[S]{};int last=0,before=0;')
 s=one(s,'int sizes[SIZE]{};','int sizes[SIZE]{};')
 s=s.replace('P+5*W','P+SIZE*W')
 span('       if(m==WIDE)','       for(int z=-1024;','''       for(int i=0;i<W;i++)add(P+W*m+i);
''')
 s=one(s,'(m==WIDE?2:7)','7')
 s=one(s,'    int n=0;\n    for(auto*x:recent){','''    b.before=b.last;b.last=b.t?b.ep.pos+1:0;
    for(int i=0;i<S;i++)b.old[i]=b.pulses[i];
    int n=0;
    for(auto*x:recent){''')
 s=one(s,'{b.ep.reset();refresh(b);}','{refresh(b);b.ep.reset();}')
 s=one(s,'scramble(idx+971)','scramble((idx<P?idx:P+4*W+(idx-P)%W)+971)')
 span('    for(int j:{1,3,6,10,17,29})',' }\n void predict(','''    const auto&s=b.ep;
    int excess=s.size(),balance=s.pos-excess;
    for(int m=0;m<SIZE;m++){
       for(int i=0;i<S;i++){
          auto u=m==6?b.old[i]:b.pulses[i];
          if(m==0)u={};
          if(m==1)u.count=0;
          if(m==2)u=Pulse{0,0,b.last};
          if(m==5)u.id=0;
          if(m==7&&!u.count)u.count=b.last;
          if(m==8)u=b.pulses[0];
          if(m==9){
             int v[S]={b.run,b.last,b.before,b.last+b.last-b.before,d,b.gap};u=Pulse{0,0,v[i]};
          }
          int rel=m==3?u.count:s.pos-u.count;
          add(u.id^scramble(rel));add(u.id^scramble(rel*2+last));
          if(i<4)add(u.id^scramble(m==3?u.count*8+int(b.outcomes&7):balance-u.count));
       }
    }
    assert(idx==P+SIZE*W);
''')
 return s
def build():
 d=ROOT/'temp/pulse';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 (d/'emission.hh').write_text(alter())
 s=Path('ng.cc').read_text()
 for a,b in [('static CBP2025 ng_reference;','#include "emission.hh"\nstatic CBP2025 ng_reference;'),
   ('gate::mode=mode;', 'marks::trial.init(first,atoi(getenv("MARKS_GAP")));gate::mode=mode;'),
   ('    ng_reference.history_update(', '    marks::trial.predict(e,pred,HitBank,TAGECONF,tage_pred,predTSC);ng_reference.history_update('),
   (' printf("%s,',' marks::trial.emit(name);printf("%s,')]:s=one(s,a,b)
 (d/'trial.cc').write_text(s)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def main():
 p=argparse.ArgumentParser();p.add_argument('--label',default='P');p.add_argument('--extended',action='store_true')
 p.add_argument('--gap',type=int,default=64);p.add_argument('--reuse',action='store_true');args=p.parse_args()
 d=ROOT/'temp/pulse' if args.reuse else build()
 reference={r['case']:r for r in csv.DictReader(open('emission_P.csv'))if r['rule']=='pulse'}
 site=Path('pulse_'+args.label+'_sites.csv');site.write_text('case,pc,boundary,n,error,'+','.join(modes)+'\n')
 with open('pulse_'+args.label+'.csv','w')as f:
    out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
    for name,path,width,count,first,ref in cases(args.extended):
       if args.extended and name in reference:continue
       cmd=[d/'trial',path,name,*map(str,[width,count,first,1,64,2 if width else 0,-1,0])]
       r=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'MARKS_PATH':str(site),'MARKS_GAP':str(args.gap)})
       if r.returncode:raise RuntimeError(r.stderr[-1000:])
       lines=r.stdout.strip().splitlines();ng=lines.pop().split(',')
       if ref:assert ng[-1]==ref
       records=[dict(zip(fields,line.split(',')[1:],strict=True))for line in lines]
       assert len(records)==len(modes) and all(z['ng']==ng[7] and z['total']==ng[5]for z in records)
       if not args.extended and args.gap==64:assert records[4]==reference[name],(records[4],reference[name])
       out.writerows(records);f.flush()
       print(name,ng[7],*[z['net']for z in records],flush=True)
if __name__=='__main__':main()
