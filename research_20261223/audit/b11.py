"""Independent full-schedule TAGE allocation replay per B11_PROTOCOL.md."""
from panel import HERE,libbuild,source_root,make,sub,check
from pathlib import Path
import argparse,csv,hashlib,os,shutil,struct,subprocess,sys,tempfile
SHA='2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87'
DOMAINS='compress int fp infra media web'.split()
MODES=['plain','opposite','same','strict']
STATS='recomputed pcs verified attempts candidates matches filtered changed_alloc penalty weaken replacement samecycle younger notstrict written depthsum aged first first_pc earliest'.split()
FIELDS='trace mode input_sha256 stream_hash start branches errors cycles saved lost net cycles_saved first_diff'.split()+STATS
def engine(lib,s):
    h=lib/'panel_hooks.h';h.write_text(sub(h.read_text(),'ordinal==400001','ordinal==800001'))
    return s
def predictor(d,extension=None,hooks=None):
    p=d/'cbp2016_tage_sc_l_192kb.h';check(hashlib.sha256(p.read_bytes()).hexdigest()==SHA,p)
    s=p.read_text()
    if extension:s=extension(d,s)
    s=sub(s,'#define PRINTSIZE','//#define PRINTSIZE')
    s=sub(s,'(PC >> (abs (logg[bank] - bank) + 1))','(PC >> ((abs (logg[bank] - bank) + 1) & 31))')
    s=sub(s,'if (nextPC < PC)','if (::b11::backward(PC,nextPC,taken))')
    k='            Tagepred (PC, hist_to_use);'
    s=sub(s,k,k+'\n            ::b11::capture(seq_no,PC,pred_time_predict,GI,GTAG,NOSKIP);')
    k='            update(PC, resolveDir, pred_taken, nextPC, pred_time_history);'
    s=sub(s,k,'            ::b11::begin(seq_no,PC,resolveDir);\n'+k+'\n            ::b11::end();')
    start=s.index('            if (ALLOC)',s.index('            bool ALLOC = ((tage_pred'))
    end=s.index('            //update predictions',start)
    alloc=s[start:end];check(alloc.count('if (NOSKIP[i])')==2,alloc[-100:])
    alloc=sub(alloc,'int T = NNN;','::b11::attempt(); int T = NNN;')
    alloc=alloc.replace('if (NOSKIP[i])','if (NOSKIP[i] && ::b11::allow(i,gtable[i][GI[i]].u,gtable[i][GI[i]].ctr))')
    check(alloc.count('gtable[i][GI[i]].tag = GTAG[i];')==2,'missing replacement')
    alloc=alloc.replace('gtable[i][GI[i]].tag = GTAG[i];','::b11::written(i); gtable[i][GI[i]].tag = GTAG[i];')
    marker='if (TICK >= BORNTICK)\n                {'
    alloc=sub(alloc,marker,marker+'\n                    ::b11::age();')
    p.write_text(s[:start]+alloc+s[end:])
    p=d/'cond_branch_predictor_interface.cc';s=p.read_text()
    check('"cbp2016_tage_sc_l_192kb.h"'in s,'wrong reference include')
    s=sub(s,'    const bool tage_sc_l_pred =','    b11::fetch=pred_cycle;\n    const bool tage_sc_l_pred =')
    s=sub(s,'            cbp2016_tage_sc_l.update(','            b11::executed=execute_cycle;\n            cbp2016_tage_sc_l.update(')
    s=sub(s,'    cbp2016_tage_sc_l.terminate();','    b11::report();cbp2016_tage_sc_l.terminate();')
    shutil.copy(HERE/'b11.h',d)
    if hooks:hooks(d)
    p.write_text('#include "b11.h"\n'+s)
    make([os.getenv('CXX','c++'),'-O3','-std=c++17','-I.','-w','-DNDEBUG','-include','algorithm','-include','vector','-include','cassert',p,'lib/libcbp.a','-lz','-o','probe'],d)
def launch(d,path,mode,trace_out=None):
    env=dict(os.environ,CRACK='2',TARGET_ORDINAL='0',B11_MODE=str(MODES.index(mode)))
    x=subprocess.run([d/'probe',path],cwd=d,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    check(x.returncode==0,(path,mode,x.returncode,x.stdout[-1200:]))
    if trace_out:trace_out(x.stdout)
    start,end,untouched=next(list(map(int,l.split()[1:]))for l in x.stdout.splitlines()if l.startswith('PANEL '))
    check(not untouched,'delay')
    r=next(dict(zip(STATS,map(int,l.split()[1:]),strict=True))for l in x.stdout.splitlines()if l.startswith('ALLOCAUDIT '))
    b=(d/'panel.bin').read_bytes();r.update(stream_hash=hashlib.sha256(b).hexdigest(),start=start,cycles=end-start,mode=mode)
    return b,r
def measure(base,body,y):
    count=err=good=bad=first=0
    for x,z in zip(struct.iter_unpack('<QIIII',base),struct.iter_unpack('<QIIII',body),strict=True):
        p,f,e,m,b=x;pt,ft,et,mt,bt=z
        if (p,m,b&1)!=(pt,mt,bt&1)or (m<=y['earliest']and x!=z):raise ValueError((x,z))
        if b!=bt and not first:first=m
        if m<=800000:continue
        count+=1;err+=bt in(1,2)
        if b!=bt:
            if bt in(1,2):bad+=1
            else:good+=1
    y.update(branches=count,errors=err,saved=good,lost=bad,net=good-bad,first_diff=first)
    check(y['filtered']==y['matches']+y.get('false_reject',0)-y.get('missed_reject',0)-(y['notstrict']if y['mode']=='strict' else 0)if y['mode']!='plain'else not y['filtered'],y)
    check(not first or (y['earliest']and first>y['earliest']),y)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--member',choices=[0,1,2],type=int,default=0)
    a=p.parse_args();root=HERE.parent/'scratch/traces/cbp'
    check(hashlib.sha256((HERE/'B11_PROTOCOL.md').read_bytes()).hexdigest()==(HERE/'b11_protocol.sha256').read_text().split()[0],'protocol')
    out=csv.DictWriter(sys.stdout,fieldnames=FIELDS,lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as t:
        d=Path(t)/'sim';libbuild(source_root()/'large',d,engine);predictor(d)
        for name in DOMAINS:
            trace=f'{name}_{a.member}_0';path=(root/(trace+'.gz')).resolve();digest=hashlib.sha256(path.read_bytes()).hexdigest()
            for mode in MODES:
                body,y=launch(d,path,mode)
                if mode=='plain':base=body;control=y
                measure(base,body,y);check(control['errors']-y['errors']==y['net'],y)
                y['cycles_saved']=control['cycles']-y['cycles']
                out.writerow(dict(y,input_sha256=digest,trace=trace));sys.stdout.flush()
                print(trace,mode,*[y[k]for k in 'errors net cycles_saved filtered changed_alloc penalty weaken replacement samecycle younger notstrict'.split()],file=sys.stderr,flush=True)
if __name__=='__main__':main()
