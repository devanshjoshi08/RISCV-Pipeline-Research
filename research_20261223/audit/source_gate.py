"""Validate 64-byte prefixes via official DPC4 instruction decoder. No full timing claims."""
from pathlib import Path
import argparse,csv,hashlib,os,subprocess,sys,tempfile,itertools
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SRC=ROOT/'scratch/champ/dpc4'
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=2400000);p.add_argument('--overlap',type=Path,required=True)
    a=p.parse_args()
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=SRC,text=True).strip()=='6513c5c45212ca677a9f046a51f278a70b0360f0'
    with tempfile.TemporaryDirectory(dir=HERE)as td:
        t=Path(td);home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
        for name in ('source_gate','source_overlap'):
            subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++17','-Iinc','-I.csconfig','-I'+home+'/include','-I..',HERE/(name+'.cc'),'-L'+home+'/lib','-lfmt','-lz','-o',t/name],check=True,cwd=SRC)
        w=None;files={};dupes=['charlie','delta','merced','whiskey']
        for group,manifest in [('gtrace_v2','gtrace_v2_prefix'),('server','server_prefix'),('server_long','server_long')]:
            for r in csv.DictReader((ROOT/'inputs'/(manifest+'.csv')).open()):
                name=r['name'];path=ROOT/'scratch/traces'/group/r['path'];assert digest(path)==r['sha256']
                ctrl=''
                if group!='server_long'and(name in dupes or name.startswith('sierra')):
                    ctrl=files[group,name]=t/(group+'_'+name+'.control')
                line=subprocess.check_output([t/'source_gate',path,str(a.limit),ctrl],text=True)
                row=dict(group=group,name=name,sha256=r['sha256']);row.update(dict(z.split('=')for z in line.split()))
                if w is None:
                    w=csv.DictWriter(sys.stdout,fieldnames=row,lineterminator='\n');w.writeheader()
                w.writerow(row);sys.stdout.flush()
                print(group,name,*[row[k]for k in 'records conditional flags_written noflagproducer oldflag repeated inconsistent invalid_nt unstable'.split()],file=sys.stderr,flush=True)
        pairs=[(('gtrace_v2',x),('server',x))for x in dupes]
        pairs.extend(itertools.combinations([k for k in files if k[1].startswith('sierra')],2))
        with a.overlap.open('w')as f:
            print('left,right,blocks,matched,diverse,diverse_matched',file=f)
            for l,r in pairs:
                for i,j in ((l,r),(r,l)):
                    out=subprocess.check_output([t/'source_overlap',files[i],files[j]],text=True).strip()
                    print('_'.join(i),'_'.join(j),out,sep=',',file=f)
if __name__=='__main__':main()
