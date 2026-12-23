"""Fixed issued-direction trajectory under a changed first DRAM refresh offset."""
from link import D,root,W,champ,replace_once
import os,csv,subprocess,hashlib,json,sys,struct,argparse
from pathlib import Path
P=W/'phase'
def build():
    P.mkdir(exist_ok=True,parents=True)
    base=champ.work/'monitor'
    s=(base/'ooo_cpu.cc').read_text()
    s=replace_once(s,'  if (!arch_instr.branch_prediction) {','''  if (arch_instr.branch==BRANCH_CONDITIONAL) {
    arch_instr.branch_prediction=phase::instance().next(arch_instr.instr_id,arch_instr.ip.to<uint64_t>(),arch_instr.branch_taken,
          arch_instr.branch_target.to<uint64_t>(),predicted_branch_target.to<uint64_t>(),always_taken,arch_instr.branch_prediction);
  }
  if (!arch_instr.branch_prediction) {''')
    s=replace_once(s,'  return stop_fetch;','''  if (warmup && arch_instr.branch==BRANCH_CONDITIONAL) stop_fetch=arch_instr.branch_taken;
  return stop_fetch;''')
    (P/'cpu.cc').write_text('#include "phase.hh"\n'+s)
    dram=(champ.d/'src/dram_controller.cc').read_text()
    dram=replace_once(dram,'  bool schedule_refresh = current_time >= last_refresh + tREF;','''  static const int phase8 = std::atoi(std::getenv("PH_EIGHTHS"));
  const auto advance = last_refresh==champsim::chrono::clock::time_point{} ? tREF*phase8/8 : tREF*0;
  bool schedule_refresh = current_time >= last_refresh + (tREF-advance);''')
    (P/'dram.cc').write_text('#include <cstdlib>\n'+dram)
    cxx=os.getenv('CXX','c++');pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    opt=[cxx,'-O3','-std=c++17','-I'+str(base),'-I'+str(D),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include']
    objs=sorted(champ.od.glob('*.cc.o'));assert len(objs)==39
    for key,stem in [('ooo_cpu','cpu'),('dram_controller','dram')]:
        subprocess.run([*opt,'-c',P/(stem+'.cc'),'-o',P/(stem+'.o')],cwd=champ.d,check=True)
        objs[objs.index(champ.od/('src_'+key+'.cc.o'))]=P/(stem+'.o')
    objs[objs.index(champ.od/'src_generated_environment.cc.o')]=base/'generated_environment.o'
    objs[objs.index(champ.od/'prefetcher_berti_berti.cc.o')]=root/'scratch/valid/bound/berti.o'
    subprocess.run([cxx,*objs,champ.od/(champ.names[0]+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',P/'driver'],cwd=champ.d,check=True)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cases',nargs='+',default=['delta','charlie'])
    ap.add_argument('--modes',nargs='+',type=int,default=[1,9])
    ap.add_argument('--advance',nargs='+',type=int,default=[0,2,4,6])
    ap.add_argument('--tag',default='phase')
    ap.add_argument('--regen',action='store_true')
    ap.add_argument('--skip-build',action='store_true')
    a=ap.parse_args()
    if not(a.regen or a.skip_build):build()
    ref={(r['case'],int(r['mode'])):r for r in csv.DictReader((D/'later.csv').open())}
    with (D/(a.tag+'.csv')).open('w')as out:
        print('case,mode,eighths,inst,cycles,miss,blocks,llc,rowhit,rowmiss,refresh,dbus,issued,tail,roi_sha,hit_sha,exe_sha',file=out)
        for name in a.cases:
            t=W/('gtrace_last_'+name+'_3508192.trace');h=champ.sha(t)
            for ph in a.advance:
                assert 0<=ph<=7
                for m in a.modes:
                    old=ref[name,m];assert old['trace_sha']==h
                    stem=name+'_'+str(m);tape=W/'later'/(stem+'.bp')
                    assert old['bp_sha']==champ.sha(tape)
                    f=lambda ext:P/(stem+'_'+str(ph)+'.'+ext)
                    env=dict(os.environ,PH_EIGHTHS=str(ph),PH_INPUT=str(tape),PH_OUTPUT=str(f('txt')),PAIR_LOG=str(f('hit')))
                    for k in ['PAIR_EARLY','PAIR_PRF']:env.pop(k,None)
                    if not a.regen:
                        with f('log').open('w')as log:subprocess.run([P/'driver','--hide-heartbeat','-w','2000000','-i','1500000','--json',f('json'),t],env=env,cwd=P,stdout=log,stderr=log,check=True)
                    assert 'Simulation complete CPU 0'in f('log').read_text()
                    r=json.loads(f('json').read_text())[0]['roi'];c=r['cores'][0]
                    v=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
                    g=champ.sha(f('hit'))
                    if not ph:
                        assert v==old['roi_sha']and g==old['block_sha'],(name,m,ph,v,old['roi_sha'])
                    assert 1500000<=c['instructions']<=1500008
                    issued,tail=map(int,f('txt').read_text().split(','))
                    blocks=sum(q[4]-q[2]for q in struct.iter_unpack('<QQ4I',f('hit').read_bytes())if q[5]&1)
                    assert len(r['DRAM'])==1
                    d=r['DRAM'][0]
                    print(name,m,ph,c['instructions'],c['cycles'],sum(c['mispredict'].values()),blocks,r['LLC']['LOAD']['miss'][0],d['RQ ROW_BUFFER_HIT'],d['RQ ROW_BUFFER_MISS'],d['REFRESHES ISSUED'],d['AVG DBUS CONGESTED CYCLE'],issued,tail,v,g,champ.sha(P/'driver'),file=out,sep=',',flush=True)
                    print(name,m,ph,c['cycles'],tail,flush=True)
if __name__=='__main__':main()
