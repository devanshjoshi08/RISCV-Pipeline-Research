"""Paired event-keyed common draws for B11, preserving native trials as separate files."""
from b11 import *
def keyed(d,s):
    shutil.copy(HERE/'b11_rng.h',d)
    rows=s.splitlines(keepends=True)
    for j,lineno in enumerate([1401,1410,1414,1681,1733,1735]):
        k=lineno-1
        rows[k]=sub(rows[k],'MYRANDOM ()','::b11::draw('+str(j)+')')
    s='#include "b11_rng.h"\n'+''.join(rows)
    k='            HistoryUpdate (PC, brtype, pred_taken, taken, nextPC);'
    i=s.index(k,s.index('void history_update (uint64_t seq_no,'))
    s=s[:i]+'            ::b11::phase(seq_no,1);\n'+s[i:]
    k='            const auto& pred_time_history = pred_time_histories.at(pred_hist_key);'
    return sub(s,k,'            ::b11::phase(seq_no,2);\n'+k)
def evaluate():
    root=HERE.parent/'scratch/traces/cbp'
    check(hashlib.sha256((HERE/'B11_KEYED.md').read_bytes()).hexdigest()==(HERE/'b11_keyed.sha256').read_text().split()[0],'protocol')
    out=csv.DictWriter(sys.stdout,fieldnames=['seed']+FIELDS,lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as t:
        d=Path(t)/'sim';libbuild(source_root()/'large',d,engine);predictor(d,keyed)
        for seed in (0,1):
            os.environ['B11_SEED']=str(seed)
            for member in (0,1):
                for name in DOMAINS:
                    trace=f'{name}_{member}_0';path=(root/(trace+'.gz')).resolve();digest=hashlib.sha256(path.read_bytes()).hexdigest()
                    for mode in ('plain','opposite'):
                        body,y=launch(d,path,mode)
                        if mode=='plain':base=body;control=y
                        measure(base,body,y);check(control['errors']-y['errors']==y['net'],y)
                        y['cycles_saved']=control['cycles']-y['cycles']
                        out.writerow(dict(y,input_sha256=digest,trace=trace,seed=seed));sys.stdout.flush()
                        print(seed,trace,mode,*[y[k]for k in 'errors net cycles_saved filtered changed_alloc'.split()],file=sys.stderr,flush=True)
if __name__=='__main__':evaluate()
