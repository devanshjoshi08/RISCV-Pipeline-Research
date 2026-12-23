"""Execute the planned PIP and RUNLTS state-advance omission controls."""
from panel import (PROFILES,prereg,sub,check,HERE,libbuild,native,source_root)
from pathlib import Path
import os,csv,sys,hashlib,struct,shutil,tempfile,subprocess
MODES=['native','one','all']
INFO='draws gates eligible skips first cursor when pc first_draw other'.split()
COLUMNS='profile trace mode input_sha256 archive_sha256 branch_sha256 branches start cycles errors'.split()+INFO+' changed added repaired first_after last_after same_pc duration_changed'.split()
def engine(lib,s):
    shutil.copy(HERE/'dead_hook.h',lib)
    s=sub(s,'   panel::fetched(piece,fetch_cycle);','   panel::fetched(piece,fetch_cycle);throttle::fetched(seq_no);')
    key='notify_instr_execute_resolve(window_entry.seq_no, window_entry.piece, window_entry.PC, window_entry.pred_taken, window_entry.exec_info, current_cycle);'
    s=sub(s,key,'throttle::enter(window_entry.seq_no,window_entry.PC,current_cycle);\n            '+key+'\n            throttle::leave();')
    s=sub(s,'   panel::report(cycle);','   throttle::report();panel::report(cycle);')
    return '#include "dead_hook.h"\n'+s
def hook(name,d):
    p=d/('cbp2016_tage_sc_l.h'if name=='pip'else 'my_cond_branch_predictor.cc')
    s=p.read_text()
    key='if ((MYRANDOM'+(' 'if name=='pip'else '')+'() & 31) != 0)'
    s=sub(s,key,key.replace('if (','if (::throttle::consume(ALLOC) && '))
    s=sub(s,'Seed++;','::throttle::draw();Seed++;')
    p.write_text('#include "lib/dead_hook.h"\n'+s)
def launch(d,path,mode):
    env=dict(os.environ,CRACK='2',TARGET_ORDINAL='0',SHORT_FORM=str(MODES.index(mode)))
    result=subprocess.run([d/'probe',path],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
    check(result.returncode==0,(mode,path,result.returncode,result.stdout[-1200:]))
    start,finish,trigger=next(list(map(int,l.split()[1:]))for l in result.stdout.splitlines()if l.startswith('PANEL '))
    check(not trigger,'unexpected clock intervention')
    info=next(dict(zip(INFO,map(int,l.split()[1:]),strict=True))for l in result.stdout.splitlines()if l.startswith('THROTTLE '))
    check(info['skips']==(0 if mode=='native'else 1 if mode=='one'else info['eligible']),info)
    b=(d/'panel.bin').read_bytes();info.update(start=start,cycles=finish-start,branch_sha256=hashlib.sha256(b).hexdigest())
    return b,info
def measure(base,trial,r):
    cursor=r['cursor']
    changes=added=repaired=first=last=same=dur=errors=count=0
    for x,y in zip(struct.iter_unpack('<QIIII',base),struct.iter_unpack('<QIIII',trial),strict=True):
        pc,f,e,m,b=x;t,ft,et,n,bt=y
        if (pc,m,b&1)!=(t,n,bt&1)or (m<=cursor and x!=y):raise ValueError((r,x,y))
        if m<=400000:continue
        count+=1;dur+=(e-f)!=(et-ft);errors+=bt in(1,2)
        if b==bt:continue
        if not first:first=m-cursor
        last=m-cursor;changes+=1;same+=pc==r['pc']
        if bt in (1,2):added+=1
        else:repaired+=1
    r.update(branches=count,errors=errors,changed=changes,added=added,repaired=repaired,first_after=first,last_after=last,same_pc=same,duration_changed=dur)
def main():
    panel=prereg();ref={(r['profile'],r['trace']):r for r in csv.DictReader(open(HERE/'panel_pairs.csv'))}
    check(hashlib.sha256((HERE/'DEAD_PROTOCOL.md').read_bytes()).hexdigest()==(HERE/'dead_protocol.sha256').read_text().split()[0],'protocol')
    out=csv.DictWriter(sys.stdout,fieldnames=COLUMNS,lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as t:
        t=Path(t);lib=t/'base';libbuild(source_root()/'large',lib,engine)
        for name in PROFILES:
            d=t/name;native(lib,name,d,hook)
            for trace,(path,digest) in panel.items():
                z=ref[name,trace]
                for mode in MODES:
                    b,r=launch(d,path,mode)
                    if mode=='native':base=b;original=r
                    measure(base,b,r)
                    for key in ['start','first','cursor','when','pc','first_draw','branches']:check(r[key]==original[key],(key,r,original))
                    if mode=='native':
                        for a,k in [('branch_sha256','control_stream'),('start','roi_fetch'),('cycles','base_cycles'),('errors','base_errors'),('branches','branches')]:check(str(r[a])==z[k],(name,trace,k,r[a],z[k]))
                    check(r['errors']==original['errors']+r['added']-r['repaired'],r)
                    out.writerow(dict(r,trace=trace,mode=mode,profile=name,input_sha256=digest,archive_sha256=z['archive_sha256']));sys.stdout.flush()
                    print(name,trace,mode,*[r[k]for k in 'draws gates eligible skips errors changed first_after cycles'.split()],file=sys.stderr,flush=True)
if __name__=='__main__':main()
