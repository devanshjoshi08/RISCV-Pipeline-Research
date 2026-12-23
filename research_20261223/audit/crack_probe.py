"""Separate value-dependent CBP uop cracking from predictor timing.

Mode 0 faithfully reuses the original reader. Mode 1 keeps a single uop per
SIMD output, exposing just its low word. Mode 2 produces two uops per non-memory
SIMD output and two per 16-byte SIMD load register. This diagnostic deliberately
retains stock operand dependency scheduling. It does not model a real vector
microarchitecture.
"""
from pathlib import Path
import argparse, csv, hashlib, os, subprocess, sys, tempfile
from cbp_probe import COLS, HERE, build, check, replace_one, source_root, window_path

def patch_reader(path):
    s=path.read_text()
    s=replace_one(s,'    uint8_t mCrackValIdx;','''    uint8_t mCrackValIdx;
    const int audit_policy = std::getenv("CRACK") ? std::atoi(std::getenv("CRACK")) : 0;
    bool audit_split() const {
       assert(audit_policy==1 || audit_policy==2);
       if(audit_policy==1)return false;
       if(!is_load(mInstr.mType))return true;
       const unsigned outputs=mInstr.mNumOutRegs - mInstr.mBaseUpdReg.has_value();
       assert(outputs>0);
       return mInstr.mMemSize>=16*outputs;
    }''')
    s=replace_one(s,'                    if(val != 0)','                    if(audit_policy ? audit_split() : val != 0)')
    s=replace_one(s,'            // Next output value is in the next 64-bit lane','''            if(audit_policy && !audit_split()){
                mCrackRegIdx++;
                mCrackValIdx+=2;
            }else{
            // Next output value is in the next 64-bit lane''')
    s=replace_one(s,'            if(start_fp_reg % 2 == 0)\n                mCrackRegIdx++;','''            if(start_fp_reg % 2 == 0)
                mCrackRegIdx++;
            }''')
    s=replace_one(s,'            mSizeFactor = mInstr.mMemSize/mMemPieces;\n        }\n        else\n','''            mSizeFactor = mInstr.mMemSize/mMemPieces;
            if(audit_policy)assert(mSizeFactor>0 && mSizeFactor*mMemPieces==mInstr.mMemSize);
        }
        else
''')
    path.write_text('#include <cstdlib>\n'+s)

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root())
    for prefix in ('a','b','c'):p.add_argument('--'+prefix,type=Path)
    p.add_argument('--groups',nargs='+',default=['a_compress'])
    p.add_argument('--profiles',nargs='+',default=['pip','large'])
    p.add_argument('--policies',nargs='+',type=int,default=[0,1,2])
    p.add_argument('--site',default='0xffffdfdf08b8')
    p.add_argument('--mine-out',type=Path,required=True)
    p.add_argument('--branches',type=Path,default=HERE.parent/'branches')
    a=p.parse_args()
    configs=[(name,a.src/name) for name in a.profiles]
    with tempfile.TemporaryDirectory(dir=HERE) as work,a.mine_out.open('w') as out:
        work=Path(work)
        mine=work/'mine'
        subprocess.run(['c++','-O3','-std=c++17',a.branches/'mine.cc','-o',mine],check=True)
        w=csv.writer(sys.stdout,lineterminator='\n')
        w.writerow(['profile','group','input_sha256','policy','timing_sha256','uops']+COLS)
        m=csv.writer(out,lineterminator='\n')
        m.writerow(['profile','policy','mode','window','pc','feature','idx','n','miss','charge','switches','saved_misses','saved_charge','val_switches','val_misses_saved','val_charge_saved'])
        for name,source in configs:
            dest=work/name
            build(source,dest,crack=True)
            for group in a.groups:
                prefix,kind=group.split('_')
                data=window_path(a,group)
                h=sha(data)
                for policy in a.policies:
                    env=dict(os.environ,TARGET=a.site,CHECKPOINTS='0',TARGET_ORACLE='0',CRACK=str(policy),RECORD_TIMING='1')
                    cmd=[dest/'probe',data]
                    run=subprocess.run(cmd,cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                    if run.returncode:raise RuntimeError(run.stdout[-2500:])
                    results,=[list(map(int,line.split()[1:])) for line in run.stdout.splitlines() if line.startswith('WINDOW_AUDIT ')]
                    check(len(results)==len(COLS),(len(results),len(COLS)))
                    times=dest/'timing.bin'
                    check(times.stat().st_size%56==0,times)
                    digest=sha(times)
                    if policy==0:
                        reference=a.src.parent/'modern'/(name+('B' if prefix=='c' else 'A'))/group/'timing.bin'
                        if reference.exists():check(sha(reference)==digest,('changed baseline',name,group,digest))
                    w.writerow([name,group,h,policy,digest,times.stat().st_size//56,*results])
                    sys.stdout.flush()
                    print(name,group,policy,'cycles',results[1],'miss',results[7],'site miss',results[17],file=sys.stderr,flush=True)
                    for mode in ('raw','logical','decode'):
                        data_mine=subprocess.check_output([mine,group,times,'4',mode],text=True)
                        for row in csv.reader(data_mine.splitlines()):m.writerow([name,policy,mode,*row])
                    out.flush()
                    times.unlink()
if __name__=='__main__':main()
