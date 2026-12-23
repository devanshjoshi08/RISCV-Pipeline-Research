"""DPC4 alias replay with ordinal-matched permanent architectural register pressure."""
from reg_audit import *
import gzip,lzma
SCANS='count seen written class_diff diff_raw diff_parent diff_byte first_parent_byte read_versions first_byte_mismatch'.split()
EXT='normalized_names max_tax final_tax tax_sum tax_blocked effective_peak common_misses tail_misses common_branches branch_hash miss_hash fetched_last renamed_last'.split()
MODES='raw full last byte'.split()
CHOICE={'triangle':'GMS-gms.triangle_count.soc','gcc':'602.gcc_s-734B','cam4':'627.cam4_s-573B'}
CFG='1C.fullBW.nopref'
def custom(t,s):
    h=(HERE/'reg_meter.h').read_text()
    h=subst(h,'namespace regmeter {','extern void reg_output();\nnamespace regmeter {')
    h=subst(h,'   std::puts("");','   reg_output(); std::puts("");')
    (t/'reg_meter.h').write_text(h)
    k='using regmeter::meter;'
    s=subst(s,k,k+'\n#include "reg_normalize.h"\nusing regnorm::tax;\nvoid reg_output(){tax.done();}')
    k='  if(!warmup){meter.step();'
    s=subst(s,k,k+'tax.step();')
    k='      if (reg_allocator.count_free_registers() < needed) {meter.blocked++;break;}'
    s=subst(s,k,'''      tax.fee=tax.extra(*rob_it);
      if (reg_allocator.count_free_registers() < needed+tax.fee) {
          meter.blocked++;
          tax.extra_stalls+=reg_allocator.count_free_registers()>=needed;
          break;
      }''')
    k='  meter.renamed++;meter.account(reg_allocator.count_free_registers());'
    s=subst(s,k,k+'\n  tax.account(instr);')
    k='  sim_stats.total_branch_types.increment(arch_instr.branch);'
    s=subst(s,k,k+'\n  if(!warmup)tax.branch(arch_instr);')
    k='      sim_stats.branch_type_misses.increment(arch_instr.branch);'
    return subst(s,k,k+'\n      if(!warmup)tax.miss(arch_instr);')
def initial(t,label):
    which=CHOICE[label];pool=HERE.parent/'scratch/traces'
    if label=='triangle':
        arr=csv.DictReader((HERE.parent/'inputs/Graph_prefix.csv').open())
        a=next(x for x in arr if x['name']==which)
        source=pool/'Graph'/a['path'];opener=gzip.open
    else:
        arr=csv.DictReader((HERE.parent/'inputs/spec17_prefix.csv').open())
        a=next(x for x in arr if x['file'].startswith(which+'.'))
        source=pool/'spec17'/a['subset']/(a['program']+'.xz');opener=lzma.open
    assert hashlib.sha256(source.read_bytes()).hexdigest()==a['sha256']
    with opener(source,'rb')as f:raw=f.read(64*1008192)
    assert len(raw)==64*1008192
    (t/'raw.trace').write_bytes(raw)
    return raw
def variant(t,raw,k):
    if k=='raw':return t/'raw.trace'
    result=subprocess.check_output([t/'mapper',t,','+k+','],input=raw,text=False)
    v=result.decode().strip().split(',')
    assert v[0]==k and v[7:10]==['0','0','0'],v
    return t/(k+'.trace')
def run_case(exe,t,label,config):
    raw=initial(t,label);digest={};dictionaries={};counts={};control={};saved={}
    os.environ.pop('REG_PLAN',None)
    base=run(exe,t/'raw.trace',EXT);first=base['first']
    controls={}
    for k in MODES:
        path=variant(t,raw,k);digest[k]=hashlib.sha256(path.read_bytes()).hexdigest()
        line=subprocess.check_output([t/'scan',t/'raw.trace',path,t/'counts',str(first),k],text=True)
        stats=dict(zip(SCANS,map(int,line.strip().split(',')),strict=True))
        assert not stats['class_diff'] and not stats[dict(raw='diff_raw',full='diff_parent',last='diff_parent',byte='diff_byte')[k]],(label,k,stats)
        dictionaries[k]=stats;counts[k]=(t/'counts').read_bytes();assert len(counts[k])==1008192
        if k!='raw':path.unlink()
    prefix=bytes(map(max,zip(*(counts[k]for k in MODES))))
    (t/'required').write_bytes(prefix)
    for k in MODES:
        path=variant(t,raw,k)
        for normalized in [0,1]:
            applied=normalized and counts[k]!=prefix
            case=digest[k],applied
            if case not in saved:
                os.environ['REG_PLAN']=str(t/'required') if applied else ''
                if k=='raw'and not applied:r=base
                else:r=run(exe,path,EXT)
                saved[case]=r
            r=saved[case]
            assert r['sha256']==digest[k] and r['first']==first,(label,k,normalized,r)
            assert r['touched']==counts[k][r['renamed_last']] and r['normalized_names']==(prefix if normalized else counts[k])[r['renamed_last']]
            assert r['branches'if 'branches'in r else 'common_branches']==base['common_branches']
            assert r['branch_hash']==base['branch_hash']and r['miss_hash']==base['miss_hash']and r['common_misses']==base['common_misses'],(label,k,normalized,r)
            assert r['renamed_last']+1==r['renamed'] and r['fetched_last']+1==r['warm']+r['hot']
            assert r['effective_peak']<=288
            print(label,k,normalized,r['roi_cycles'],r['touched'],r['max_tax'],r['blocked'],r['tax_blocked'],r['common_misses'],r['tail_misses'],file=sys.stderr,flush=True)
            yield dict(r,**dictionaries[k],subject=label,config=config,mode=k,normalized=normalized,reserve_effective=int(applied))
        if k!='raw':path.unlink()
def main():
    p=argparse.ArgumentParser();p.add_argument('cases',nargs='*',default=list(CHOICE));p.add_argument('--config',default=CFG)
    args=p.parse_args()
    assert hashlib.sha256((HERE/'REG_NORMALIZE.md').read_bytes()).hexdigest()==(HERE/'reg_normalize.sha256').read_text().split()[0]
    w=csv.DictWriter(sys.stdout,fieldnames=['subject','mode','normalized','reserve_effective','config']+FIELDS+EXT+SCANS+'warmup_instructions warmup_cycles roi_instructions roi_cycles sha256'.split(),lineterminator='\n');w.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);exe=build(t,args.config,custom)
        for src,name in ((HERE.parent/'correction/map.cc','mapper'),(HERE/'reg_scan.cc','scan')):
            subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',src,'-o',t/name],check=True)
        for label in args.cases:
            print('begin',label,file=sys.stderr,flush=True)
            for row in run_case(exe,t,label,args.config):
                w.writerow(row);sys.stdout.flush()
if __name__=='__main__':main()
