"""Budgeted independent B11 scheduler and immediate stall controls."""
from b11 import *
from collections import Counter
BSTAT='pc_hits pc_alias pc_evictions concurrent max_callbacks peak_pending multiple_live cycles_with_callbacks same_set same_pc false_reject missed_reject'.split()
NEW='charge charge_med charge95 charge99 max_charge charge64 saved lost net cycles_saved saved_charge lost_charge shared_charge_diff saved64 lost64 biggest_win biggest_loss first_diff'.split()
COLS=['trace','mode','input_sha256','stream_hash','start','branches','errors','cycles']+NEW+STATS+BSTAT
def attach(lib,s):
    s=engine(lib,s)
    p=lib/'panel_hooks.h'
    h=sub(p.read_text(),'inline FILE* out=nullptr;', '''inline FILE* out=nullptr;
inline FILE* stalls=nullptr;
inline void penalty(U predicted,U executed,U before,U after,bool mistake){
 if(!stalls)stalls=std::fopen("stall.bin","wb");
 if(!stalls||before<predicted||after<before||after>UINT32_MAX)std::abort();
 auto stall=uint32_t(after-before);
 if((mistake?executed>before?executed-before:0:0)!=stall)std::abort();
 if(std::fwrite(&stall,sizeof(stall),1,stalls)!=1)std::abort();
}''')
    h=sub(h,'    if(ordinal!=2400000','    if(!stalls||std::fclose(stalls))std::abort();\n    if(ordinal!=2400000')
    p.write_text(h)
    s=sub(s,'   bool br_mispred = false;', '   const auto stall_base=fetch_cycle;\n   bool br_mispred = false;')
    return sub(s,'       panel::record(inst->pc,','       panel::penalty(predict_cycle,exec_cycle,stall_base,fetch_cycle,br_mispred);\n       panel::record(inst->pc,')
def build(d,banks):
    def header(d,s):
        return sub(s,'#define NBANKHIGH 20',f'#define NBANKHIGH {banks}')
    def instrument(d):
        shutil.copy(HERE/'b11_budget.h',d)
        p=d/'b11.h';s=p.read_text()
        s=sub(s,'high?40960:20480',f'high?{banks*2048}:20480')
        s=sub(s,'(high?20:10)',f'(high?{banks}:10)')
        s=sub(s,'inline Counts a{};','inline Counts a{};\n#include "b11_budget.h"')
        s=sub(s,'    q={panel::ordinal,id,pc,fetch,v};','    q={panel::ordinal,id,pc,fetch,v};\n    if(++budget::queued>budget::peak)budget::peak=budget::queued;')
        s=sub(s,' if(measure)a.verified++;',' if(measure)a.verified++;\n budget::observe();')
        s=sub(s,' (*state)[outcome].append(*current);',' budget::insert();\n (*state)[outcome].append(*current);')
        s=sub(s,' if(!any||mode==Plain',' any=budget::matches(i,any);\n if(!any||mode==Plain')
        s=sub(s,'inline void report(){','inline void report(){\n budget::report();')
        p.write_text(s)
    predictor(d,header,instrument)
def sample(d,path,mode):
    budget={}
    def parse(s):
        budget.update(next(dict(zip(BSTAT,map(int,l.split()[1:]),strict=True))for l in s.splitlines() if l.startswith('BUDGET ')))
    body,y=launch(d,path,mode,parse);y.update(budget)
    stalls=(d/'stall.bin').read_bytes()
    check(len(stalls)*6==len(body),'stall length')
    return body,memoryview(stalls).cast('I'),y
def paired(x,y,mode):
    raw,charge,old=x;body,cost,stats=y
    if mode=='full':measure(raw,body,stats)
    elif mode=='small':measure(body,body,stats)
    elif mode=='compact':measure(raw,body,stats)
    gains=[];regress=[];allcost=[];shared=0;first=0
    for t,(u,v)in enumerate(zip(struct.iter_unpack('<QIIII',raw),struct.iter_unpack('<QIIII',body),strict=True)):
        pc,f,e,m,b=u;p2,f2,e2,m2,b2=v
        if(pc,m,b&1)!=(p2,m2,b2&1):raise ValueError((u,v))
        if b!=b2 and not first:first=m
        if m<=800000:continue
        xbad=b in(1,2);ybad=b2 in(1,2)
        if ybad:allcost.append(cost[t])
        if xbad and ybad:shared+=charge[t]-cost[t]
        elif xbad:gains.append(charge[t])
        elif ybad:regress.append(cost[t])
    size=len(allcost);allcost.sort()
    check(size==stats['errors'] and old['errors']-size==len(gains)-len(regress),stats)
    if mode in('full','compact'):check(stats['first_diff']==first and stats['saved']==len(gains)and stats['lost']==len(regress),stats)
    cap=lambda z:sum(min(x,64) for x in z)
    return dict(stats,mode=mode,charge=sum(allcost),charge_med=allcost[size//2],charge95=allcost[int(.95*size)],charge99=allcost[int(.99*size)],max_charge=max(allcost),charge64=cap(allcost),saved=len(gains),lost=len(regress),net=len(gains)-len(regress),cycles_saved=old['cycles']-stats['cycles'],saved_charge=sum(gains),lost_charge=sum(regress),shared_charge_diff=shared,saved64=cap(gains),lost64=cap(regress),biggest_win=max(gains,default=0),biggest_loss=max(regress,default=0),first_diff=first)
def capacity():
    root=HERE.parent/'scratch/traces/cbp'
    check(hashlib.sha256((HERE/'B11_BUDGET.md').read_bytes()).hexdigest()==(HERE/'b11_budget.sha256').read_text().split()[0],'protocol')
    prior={r['trace']:r for p in ('b11_base.csv','b11_member1.csv')for r in csv.DictReader(open(HERE/p))if r['mode']=='plain'}
    out=csv.DictWriter(sys.stdout,fieldnames=COLS,lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as t:
        full=Path(t)/'full';small=Path(t)/'small';libbuild(source_root()/'large',full,attach);shutil.copytree(full,small)
        build(full,20);build(small,18)
        for member in (0,1):
            for name in DOMAINS:
                trace=f'{name}_{member}_0';path=(root/(trace+'.gz')).resolve();digest=hashlib.sha256(path.read_bytes()).hexdigest()
                a=sample(full,path,'plain');b=sample(small,path,'plain');c=sample(small,path,'opposite')
                check(a[2]['stream_hash']==prior[trace]['stream_hash']and digest==prior[trace]['input_sha256'],trace)
                for mode,x,y in [('full',a,a),('small',a,b),('compact',b,c),('compact_full',a,c)]:
                    r=paired(x,y,mode)
                    check(int(prior[trace]['branches'])==r['branches'],r)
                    if mode=='compact':check(r['cycles_with_callbacks']+r['concurrent']==r['verified'],r)
                    if mode=='full':check(r['errors']==int(prior[trace]['errors'])and r['cycles']==int(prior[trace]['cycles']),r)
                    out.writerow(dict(r,input_sha256=digest,trace=trace));sys.stdout.flush()
                    print(trace,mode,*[r[k]for k in 'errors net cycles_saved saved_charge lost_charge shared_charge_diff charge_med charge95 charge99'.split()],file=sys.stderr,flush=True)
if __name__=='__main__':capacity()
