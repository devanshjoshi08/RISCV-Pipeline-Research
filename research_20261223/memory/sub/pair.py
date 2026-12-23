from pathlib import Path
import os,sys,tempfile,subprocess,hashlib,re,lzma,zlib,gzip,csv,struct,collections,statistics
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CH=ROOT/'scratch/champ'
D=CH/'dpc4';OBJ=CH/'build'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def edit(s,key,value):
   assert s.count(key)==1,(key,s.count(key))
   return s.replace(key,value)
def cpu():
   src=CH/'ip/ooo_cpu.cc';assert digest(src)=='d78aad31d1a1629b8f0cb47d7e669d5b28aed070f31efa41189759993aafc120'
   s=src.read_text()
   k='#include "util/span.h"';s=edit(s,k,k+'\n#include "watch.hh"')
   k='    roi_stats = sim_stats;';s=edit(s,k,k+'\n    if(!warmup)watch::state.end();')
   k='  sim_stats.total_branch_types.increment(arch_instr.branch);';s=edit(s,k,k+'\n  watch::state.begin(arch_instr.instr_id,warmup,int(arch_instr.branch));')
   k='    const auto physical=reg_allocator.rename_src_register(src_reg);'
   s=edit(s,k,'    bool had=reg_allocator.isAllocated(src_reg);\n'+k)
   k='      instr.source_registers[kept++]=physical;'
   s=edit(s,k,k+'\n      if(!had)watch::state.writer(0,physical);\n      watch::state.parent(instr.instr_id,physical);')
   k='    dreg = reg_allocator.rename_dest_register(dreg, instr.instr_id);'
   s=edit(s,k,k+'\n    watch::state.writer(instr.instr_id,dreg);')
   k='  instr.executed = true;'
   s=edit(s,k,k+'\n  watch::state.execute(instr.instr_id,(current_time.time_since_epoch()/clock_period),!instr.source_memory.empty(),instr.is_branch);')
   k='rob_it->completed_mem_ops == rob_it->num_mem_ops()'
   s=edit(s,k,k+' && watch::state.causal.ready(watch::state.time,rob_it->instr_id,watch::state.hot)')
   k='  instr.completed = true;'
   s=edit(s,k,k+'\n  watch::state.time.at(instr.instr_id).done=(current_time.time_since_epoch()/clock_period);')
   k='        lq_entry->fetch_issued = true;'
   s=edit(s,k,k+'\n        watch::state.issue(lq_entry->instr_id,(current_time.time_since_epoch()/clock_period),lq_entry->virtual_address.to<uint64_t>());')
   k='  data_packet.ip = lq_entry.ip;'
   s=edit(s,k,k+'\n  watch::state.bus=L1D_bus.lower_level;\n  data_packet.instr_depend_on_me.push_back(watch::token|lq_entry.instr_id);')
   a=s.index('  auto l1d_it = std::begin(L1D_bus.lower_level->returned);')
   b=s.index('  return progress;',a)
   s=s[:a]+'''  auto l1d_it = std::begin(L1D_bus.lower_level->returned);
  auto& meter=watch::state;
  auto now=static_cast<watch::T>((current_time.time_since_epoch()/clock_period));
  for (champsim::bandwidth l1d_bw{L1D_BANDWIDTH}; l1d_bw.has_remaining() && l1d_it != std::end(L1D_bus.lower_level->returned); l1d_bw.consume(), ++l1d_it) {
    auto& ids=l1d_it->instr_depend_on_me;
    int source=meter.packet(ids,now);
    unsigned count=0;
    for(auto& entry:LQ)if(entry && entry->fetch_issued &&
            champsim::block_number{entry->virtual_address}==champsim::block_number{l1d_it->v_address}){
        if(meter.assign(entry->instr_id,ids,source,now,warmup,entry->virtual_address.to<uint64_t>()^l1d_it->v_address.to<uint64_t>())){
            count++;
            meter.named+=meter.time.at(entry->instr_id).own;
        }
    }
    meter.peak=std::max(meter.peak,count);
    meter.pairs+=count;
    ++progress;
  }
  L1D_bus.lower_level->returned.erase(std::begin(L1D_bus.lower_level->returned),l1d_it);
  std::vector<std::pair<watch::T,int>> ready;
  for(int k=0;k<int(LQ.size());k++)if(LQ[k]&&LQ[k]->fetch_issued){
      auto i=LQ[k]->instr_id;
      auto&q=meter.time.at(i);
      if(q.match&&q.ready<=now)ready.push_back({i,k});
  }
  if(!warmup){
      meter.maxready=std::max(meter.maxready,watch::T(ready.size()));
      if(meter.limit&&int(ready.size())>meter.limit){
         std::sort(ready.begin(),ready.end());ready.resize(meter.limit);meter.busy++;
      }
  }
  for(auto [i,k]:ready){
      auto& entry=LQ[k];
      assert(entry&&entry->instr_id==i);
      meter.finish(i,now);
      entry->finish(std::begin(ROB),std::end(ROB));
      entry.reset();
      ++progress;
  }
''' +s[b:]
   return s
def cache():
   path=D/'src/cache.cc';assert digest(path)=='ffb75da6ca78d6ed3eb204139e13dbc9f55282f8dbb55e39d276fc5df162be82'
   s=path.read_text()
   k='#include "util/span.h"';s=edit(s,k,k+'\n#include "watch.hh"')
   k='  return [time = current_time + (warmup ? champsim::chrono::clock::duration{} : HIT_LATENCY), ul]'
   s=edit(s,k,k.replace(', ul]',', ul, this]'))
   for k,obj,stage in [('    retval.event_cycle = time;','retval',1),('  const auto hit = (way != set_end);','handle_pkt',2),('    response_type response{handle_pkt.address, handle_pkt.v_address, way->data, metadata_thru, handle_pkt.instr_depend_on_me};','handle_pkt',3),('  response_type response{fill_mshr.address, fill_mshr.v_address, fill_mshr.data_promise->data, metadata_thru, fill_mshr.instr_depend_on_me};','fill_mshr',4)]:
      s=edit(s,k,k+'\n    if(NAME=="cpu0_L1D")watch::state.stage('+obj+'.instr_depend_on_me,'+str(stage)+',current_time.time_since_epoch()/clock_period);')
   k='  sim_stats.misses.increment(std::pair{handle_pkt.type, handle_pkt.cpu});\n\n  return true;\n}\n\nbool CACHE::handle_write'
   return edit(s,k,'  if(NAME=="cpu0_L1D")watch::state.stage(handle_pkt.instr_depend_on_me,6,current_time.time_since_epoch()/clock_period);\n'+k)
def channel():
   path=D/'src/channel.cc';assert digest(path)=='de7885b92e417ce576dc04caba681cbcc20b393d737e8168fcfa14bdc78ba057'
   s=path.read_text()
   k='#include "channel.h"';s=edit(s,k,k+'\n#include "watch.hh"')
   k='} else if (do_collision_for_merge(std::begin(RQ), rq_it, *rq_it, read_shamt)) {'
   s=edit(s,k,'} else if (!(watch::state.bus==this && watch::state.hot && watch::state.noMerge) && do_collision_for_merge(std::begin(RQ), rq_it, *rq_it, read_shamt)) {')
   k='      sim_stats.WQ_FORWARD++;\n      rq_it = RQ.erase(rq_it);'
   return edit(s,k,'      if(watch::state.bus==this)watch::state.wq(rq_it->instr_depend_on_me);\n'+k)
def build(tmp,config):
   cxx=os.getenv('CXX','c++');home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
   assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=D,text=True).strip()=='6513c5c45212ca677a9f046a51f278a70b0360f0'
   for name,src in [('cpu',cpu()),('cache',cache()),('channel',channel())]:
      path=tmp/(name+'.cc');path.write_text(src)
      subprocess.run([cxx,'-std=c++17','-O3','-Wno-deprecated-declarations','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+home+'/include','-I'+str(HERE),'-c',path,'-o',tmp/(name+'.o')],cwd=D,check=True)
   objs=[p for p in sorted(OBJ.glob('*.cc.o')) if p.name not in ('src_ooo_cpu.cc.o','src_cache.cc.o','src_channel.cc.o','src_generated_environment.cc.o')]
   assert len(objs)==35
   exe=tmp/'snoop'
   subprocess.run([cxx,*objs,tmp/'cpu.o',tmp/'cache.o',tmp/'channel.o',CH/'monitor/generated_environment.o',OBJ/(config+'.o'),'-L'+home+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=D,check=True)
   subprocess.run([cxx,'-std=c++20','-O3',ROOT/'correction/map.cc','-o',tmp/'mapper'],check=True)
   return exe
def sources(tmp,name):
   if ':' in name:
      group,case=name.split(':')
      r=next(x for x in csv.DictReader((ROOT/'inputs/spec17_prefix.csv').open()) if x['subset']==group and x['program']==case)
      p=ROOT/'scratch/traces/spec17'/group/(case+'.xz')
   else:
      r=next(x for x in csv.DictReader((ROOT/'inputs/Graph_prefix.csv').open()) if x['name']==name)
      p=ROOT/'scratch/traces/Graph'/r['path']
   assert digest(p)==r['sha256']
   with (lzma.open if str(p).endswith(('.xzprefix','.xz')) else gzip.open)(p,'rb') as f:raw=f.read(64*1008192)
   assert len(raw)==64*1008192
   (tmp/'raw.trace').write_bytes(raw)
   subprocess.run([tmp/'mapper',tmp,',byte,'],input=raw,stdout=subprocess.DEVNULL,check=True)
   for z in csv.DictReader((ROOT/'correction/graph_map.csv').open()):
      if z['case']==name and z['skip']=='0' and z['mode'] in ('raw','byte'):assert z['trace']==digest(tmp/(z['mode']+'.trace'))
def run(tmp,exe,case,mode,config,early,tag,bw,floor):
   log=tmp/'samples'
   env=dict(os.environ,PAIR_LOG=str(tmp/'events'),WATCH_LOG=str(log),WATCH_TAG=str(tag),WATCH_BW=str(bw),WATCH_MIN=str(floor))
   if (tmp/'meta').exists():env['WATCH_WIDTH']=str(tmp/'meta')
   else:env.pop('WATCH_WIDTH',None)
   for k in ('PAIR_PRF','PAIR_EARLY'):env.pop(k,None)
   if early:env['PAIR_EARLY']='1'
   result=subprocess.run([exe,'-w','150000','-i','850000','--hide-heartbeat',tmp/(mode+'.trace')],cwd=tmp,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
   body=result.stdout
   if result.returncode:raise RuntimeError(result.returncode,body[-1600:])
   meta=next(dict(zip('first last busy maxready packets absent peak pairs named'.split(),map(int,line.split()[1:]),strict=True))for line in body.splitlines() if line.startswith('WATCH '))
   n,cycles=map(int,re.search(r'Simulation complete CPU 0 instructions: (\d+) cycles: (\d+)',body).groups())
   result=dict(case=case,mode=mode,config=config,early=early,tag=tag,bw=bw,floor=floor,instructions=n,cycles=cycles,events=digest(tmp/'events'),**meta)
   if (tmp/'meta').exists():
      result['typeMismatch'],result['trueBranch']=next(map(int,line.split()[1:]) for line in body.splitlines() if line.startswith('WIDTH '))
   if int(os.getenv('WATCH_CAUSAL','0')):
      result['gated'],result['stallCheck']=next(map(int,line.split()[1:]) for line in body.splitlines() if line.startswith('CAUSAL '))
   if os.getenv('WATCH_NO_RQ'):result['noreq']=int(os.getenv('WATCH_NO_RQ'))
   if not any((tag,bw,floor)) and not os.getenv('WATCH_NO_RQ'):
      for file in sorted((ROOT/'correction').glob('ip_*_timing_detail.csv')):
          for r in csv.DictReader(file.open()):
             if (r['case'],r['mode'],r['config'],r['early'],r['skip'])==(case,mode,config,str(early),'0'):
                assert (n,cycles,result['events'])==(int(r['instructions']),int(r['cycles']),r['events_sha']),r
   return result,log
def study(cases,controls,config='1C.fullBW.nopref',mode='byte',early=0):
  with tempfile.TemporaryDirectory(dir=HERE.parent/'.build',prefix='watch.') as d:
    tmp=Path(d);exe=build(tmp,config)
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++17',HERE/'score.cc','-o',tmp/'score'],check=True)
    writer=None
    for case in cases:
       sources(tmp,case)
       for control in controls:
          tag,bw,floor=control
          row,log=run(tmp,exe,case,mode,config,early,tag,bw,floor)
          if not any(control):
             log.rename(tmp/'anchor');log=tmp/'anchor'
          metrics=subprocess.check_output([tmp/'score',tmp/'anchor',log],text=True).splitlines()
          row.update({key:int(val) for key,val in (line.split() for line in metrics)})
          if not writer:
             writer=csv.DictWriter(sys.stdout,fieldnames=row.keys(),lineterminator='\n');writer.writeheader()
          writer.writerow(row);sys.stdout.flush()
if __name__=='__main__':
   targets=sys.argv[1:]
   controls=[tuple(map(int,k.split('.'))) for k in os.getenv('ARMS','0.0.0,1.0.0,0.2.0').split(',')]
   assert controls[0]==(0,0,0)
   study(targets,controls,os.getenv('CFG','1C.fullBW.nopref'),os.getenv('SOURCE','byte'),int(os.getenv('EARLY','0')))
