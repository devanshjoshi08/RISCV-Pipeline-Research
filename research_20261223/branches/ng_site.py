"""Export native RNG branch decisions with the 64-bit mask + history controls."""
from pathlib import Path
from ng_source import fresh,adjust,stage
import argparse,os,subprocess,csv
def build(d):
 d.mkdir(parents=True,exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 st=Path('ng.cc').read_text()
 for src,dst in [
   (' deque<Pending> q;', ''' FILE* report=fopen(getenv("SITE_OUTPUT"),"w");assert(report);
 fprintf(report,"macro,pc,taken,prediction,hit,alt,tage,tsc,confidence\\n");
 deque<Pending> q;'''),
   ('    ng_reference.history_update(','''    fprintf(report,"%d,0x%llx,%d,%d,%d,%d,%d,%d,%d\\n",e.n+1,
      (unsigned long long)e.pc,int(e.taken),int(pred),int(HitBank),int(AltBank),
      int(tage_pred),int(predTSC),int(TAGECONF));
    ng_reference.history_update('''),
   (' printf("%s,',' fclose(report);printf("%s,')]:
    assert st.count(src)==1
    st=st.replace(src,dst)
 (d/'site.cc').write_text(st)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.',d/'site.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('case');p.add_argument('--lag',default=64,type=int)
 p.add_argument('--warmup',default=400000,type=int);args=p.parse_args()
 d=Path('temp/ng_site');build(d)
 src=Path('../scratch/traces/cbp')/(args.case+'.gz')
 assert src.is_file() and args.case.split('_')[1] in ('0','1','2')
 out=d/f'{args.case}.lag{args.lag}.csv'
 r=subprocess.run([d/'trial',src,args.case,'0','2400000',str(args.warmup),'1',str(args.lag),'0','-1','0'],env={**os.environ,'SITE_OUTPUT':str(out)},capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stderr[-600:])
 z=r.stdout.strip().split(',')
 n=bad=0
 for row in csv.DictReader(out.open()):
   if int(row['macro'])>args.warmup:n+=1;bad+=row['taken']!=row['prediction']
 assert n==int(z[5]) and bad==int(z[7])
 print(out,n,bad,z[-1])
if __name__=='__main__':main()
