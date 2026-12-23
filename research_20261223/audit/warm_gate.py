"""Force one direction stream and change only its warm conditional fetch stops."""
from reg_audit import *
import struct,json
from warm_match import analyse
from collections import Counter
ROOT=HERE.parent
T=ROOT/'scratch/timed'
PYTH=D/'prefetcher/pythia'
CFG='1C.fullBW.baseline'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def patch_src():
    p=CH/'monitor/ooo_cpu.cc';assert sha(p)=='45f6a66fd9ba55fdd17a2928f1ffdb68bead00a55895ee457a356697a361714f'
    cpu=p.read_text();k='  if (!arch_instr.branch_prediction) {'
    cpu=subst(cpu,k,'''  const bool target_hit=predicted_branch_target==arch_instr.branch_target;
  arch_instr.branch_prediction=check::trial().forecast(arch_instr.instr_id,arch_instr.ip.to<uint64_t>(),
   current_time.time_since_epoch()/clock_period,warmup,arch_instr.branch==BRANCH_CONDITIONAL,arch_instr.branch_taken,always_taken,arch_instr.branch_prediction);
'''+k)
    cpu=subst(cpu,'  return stop_fetch;','''  return check::trial().stop(arch_instr.instr_id,warmup,arch_instr.branch==BRANCH_CONDITIONAL,arch_instr.branch_taken,target_hit,stop_fetch);''')
    p=D/'src/cache.cc';assert sha(p)=='ffb75da6ca78d6ed3eb204139e13dbc9f55282f8dbb55e39d276fc5df162be82'
    cache=p.read_text();k='    metadata_thru = impl_prefetcher_cache_operate(module_address(handle_pkt), handle_pkt.ip, hit, useful_prefetch, handle_pkt.type, metadata_thru);'
    cache=subst(cache,k,'''    if(NAME=="cpu0_L2C") check::trial().begin(handle_pkt.instr_id,handle_pkt.ip.to<uint64_t>(),handle_pkt.v_address.to<uint64_t>(),handle_pkt.address.to<uint64_t>(),champsim::to_underlying(handle_pkt.type),warmup,current_time.time_since_epoch()/clock_period);
'''+k)
    p=PYTH/'learning_engine_featurewise.cc';assert sha(p)=='37b21e875aa1c9b1436a5edb703c8628ff4ff3aadf5ab8c689a6c203ad86535f'
    src=p.read_text()
    src=subst(src,'''    if ((*m_explore)(m_generator)) {
      action = (*m_actiongen)(m_generator); // take random action''','''    const bool exp=(*m_explore)(m_generator);
    const unsigned draw=exp?(*m_actiongen)(m_generator):0;
    if(check::trial().explore(draw,exp)){
      action=check::trial().c.draw;''')
    k='  return action;\n}\n\nvoid LearningEngineFeaturewise::learn'
    src=subst(src,k,'  check::trial().end(action,state->pc);\n'+k)
    return {'src_ooo_cpu':cpu,'src_cache':cache,'prefetcher_pythia_learning_engine_featurewise':src}
def build(t):
    cxx=os.getenv('CXX','c++');home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    opts=['-std=c++17','-O3','-Wno-deprecated-declarations','-Wno-format','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+home+'/include','-I'+str(HERE),'-I'+str(PYTH),'-I'+str(CH/'monitor')]
    objects=sorted(OBJ.glob('*.cc.o'));assert len(objects)==39
    objects[objects.index(OBJ/'src_generated_environment.cc.o')]=CH/'monitor/generated_environment.o'
    for name,src in patch_src().items():
        path=t/(name+'.cc');obj=t/(name+'.o')
        path.write_text('#include "warm_event.hh"\n'+src)
        subprocess.run([cxx,*opts,'-c',path,'-o',obj],cwd=D,check=True)
        objects[objects.index(OBJ/(name+'.cc.o'))]=obj
    exe=t/'probe'
    subprocess.run([cxx,*objects,OBJ/(CFG+'.o'),'-L'+home+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=D,check=True)
    return exe
def inputs(t):
    files=[T/'native'/('tango_20_'+str(i)+'.bp')for i in (0,9)]
    ref={int(x['id']):x for x in csv.DictReader((ROOT/'timed/native.csv').open())if x['case']=='tango'}
    assert sha(T/'tango.trace')==ref[0]['trace_sha']==ref[9]['trace_sha']
    assert list(map(sha,files))==[ref[m]['predict_sha']for m in (0,9)]
    A,B=[list(struct.iter_unpack('<Q4I8B',p.read_bytes()))for p in files]
    swaps=0
    with (t/'choice').open('wb')as f:
        for j,b in enumerate(B):
            sw=False
            if b[1]<500000:
                a=A[j];assert all(a[k]==b[k]for k in (0,1,5,7))
                sw=a[10]!=b[10];swaps+=sw
            f.write(struct.pack('<QI4B',b[0],b[1],b[5],b[10],sw,b[7]))
    assert swaps==455
def run(t,exe,a,p):
    env=dict(os.environ,PAIR_LOG=str(t/'hit'),A_STOP=str(a),PF_POLICY=str(p))
    for k in ('PAIR_EARLY','PAIR_PRF'):env.pop(k,None)
    proc=subprocess.run([exe,'-w','500000','-i','1000000','--hide-heartbeat','--json',t/'j',T/'tango.trace'],cwd=t,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if proc.returncode:raise RuntimeError(proc.returncode,proc.stdout[-1500:])
    fast,fc=map(int,re.search(r'Warmup complete CPU 0 instructions: (\d+) cycles: (\d+)',proc.stdout).groups())
    j=json.loads((t/'j').read_text())[0]['roi'];c=j['cores'][0]
    digest=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
    metrics=list(map(int,next(v.split()[1:]for v in proc.stdout.splitlines() if v.startswith('WARMGATE '))))
    assert metrics[3:7]==[455,184,a*184,0],metrics
    if p==0:
        ref=next(x for x in csv.DictReader((ROOT/'warm/steer.csv').open())if x['pre']=='1'and x['mode']==str(a))
        assert int(ref['warm_ret'])==fast and int(ref['warm_cycles'])==fc
        assert int(ref['cycles'])==c['cycles'] and digest==ref['roi_sha'] and sha(t/'hit')==ref['miss_sha']
    print('run',p,a,fast,fc,c['instructions'],c['cycles'],*metrics,digest,sha(t/'hit'),sha(t/'schedule'),sha(t/'pf'),sep=',',flush=True)
    return (t/'schedule').read_bytes(),(t/'pf').read_bytes()
def main():
    assert sha(HERE/'WARM_GATE.md')==(HERE/'warm_gate.sha256').read_text().split()[0]
    print('record,policy,alt_stops,warm_ret,warm_cycles,inst,cycles,controls,issued_all,fast,diffs,stops,changed,tail,fast_stop,roi,events,fetch,pf',flush=True)
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);exe=build(t);inputs(t)
        for p in [0,1]:
            x=run(t,exe,0,p);y=run(t,exe,1,p);analyse(p,x,y)
if __name__=='__main__':main()
