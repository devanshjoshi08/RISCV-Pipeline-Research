from tiles_run import series,ROOT
from ng_source import adjust,fresh,directory
import argparse,os,subprocess,re
modes=['all','visible','skip','taken','prior_tk','prior_pc','all_skip','ta_vis','ta_all','vi_ta','vi_all','al_vis','ta_skip','tv_skip','tv_ever','tv_never','tv_bim','tv_sc','tv_tag','tv_sample','tv_bias','tv_bloom','tv_only','tv_fair','tv_hitsc','tv_hittag','tv_quarter','tv_global','tv_repeat','tv_first','nr_hitsc','nr_skip','samp_sc','samp_fake','samp_rev','samp_late','samp_tok','allo_skip','allo_hit','deny_skip','deny_hit','raw_skip','raw_hit','xs_only','xs_launch','nr_low','mpp_prior','mpp_inc','mpp_sc','mpp_plus','mpp_tage','default_t','mpp_life','mpp_lifeplus','inj_prior','raw_only','bim_restore','first_restore','return_restore','balanced_all','raw_all','noalloc_low','train_low','assert_low']
from hidden_parts import controls,parts,names
for label in ['low','coupled','raw']:
 modes.extend([label+'_'+n for n in names]+['invalid']*(64-len(names)))
def build():
 d=ROOT/'temp/hidden_source';d.mkdir(exist_ok=True,parents=True)
 from hidden_route import inject
 source=inject(adjust(fresh(),'wide'))
 start=source.index('    if ((taken) || (PCBRANCH > branchTarget))')
 middle=source.index('    int T =       PCBR ^',start)
 tail=source.index('    active_hist.F_TaIMLI =',middle)
 end=source.index('  }',tail)
 source=source[:start]+'    if(ht::local){\n'+source[start:middle]+'    }if(ht::global){\n'+source[middle:tail]+'    }if(ht::local){\n'+source[tail:end]+'    }\n'+source[end:]
 spot=source.index('    bool DONE = false;',source.index('  void update (uint64_t  PCBRANCH'))
 begin=source.index('#ifdef SC',spot)
 finish=source.index('    //TAGE UPDATE',begin)
 source=source[:begin]+'if(ht::learnsc){\n'+source[begin:finish]+'}if(!ht::learnglobal)return;\n'+source[finish:]
 (d/'seznec_cbp2025.h').write_text(controls(source))
 (d/'parts.h').write_text('static constexpr int parts[]={'+','.join(map(str,parts.values()))+'};\n')
 (d/'LICENSE').write_bytes((directory('native')/'LICENSE').read_bytes())
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I'+str(d),'hidden.cc','-lz','-llzma','-lzstd','-o','temp/hidden'],check=True)
def main():
 a=argparse.ArgumentParser()
 a.add_argument('datasets',nargs='+')
 a.add_argument('--label',default='P')
 a.add_argument('--match',default='.')
 a.add_argument('--delay',type=int,default=64)
 a.add_argument('--warmup',type=int,default=-1)
 a.add_argument('--bim',type=int,default=-1,choices=range(-4,4))
 a.add_argument('--hidden-base',action='store_true')
 a.add_argument('--fixed-drain',action='store_true')
 a.add_argument('--profile',type=int,default=0)
 a.add_argument('--seed',type=int,default=-1)
 a.add_argument('--size',type=int,default=4096)
 a.add_argument('--mask',type=int,default=127)
 a.add_argument('--pack',type=int,default=3)
 a.add_argument('--reuse',action='store_true')
 args=a.parse_args()
 if not args.reuse:build()
 assert 0<=args.profile<=3 and (not args.profile or args.mask<1<<len(parts))
 assert args.size>=4 and args.size.bit_count()==1
 for ds in args.datasets:
  with open(f'hidden-{args.label}-{ds}.csv','w') as fp,open(f'margin-{args.label}-{ds}.csv','w') as stats,open(f'route-{args.label}-{ds}.csv','w') as routes:
    print('case,mode,packed,seed,'+','.join(p+'_'+f for p in ['hit','target','hidden'] for f in ['train','wrong_longest','wrong_tsc','accepted','writes','resets']),file=routes)
    print('case,mode,packed,hits,negative,miss,tage,sign,intercept,warm1,warm8,warm32,best1,best8,best32',file=stats)
    print('case,entries,mode,packed,delay,n,nt,hidden,cold,stable,evicted,hits,miss,target,other,ntmiss,tkmiss,kept,affected,near,nearerr,updates,start',file=fp)
    for case,path,width,count,*_ in series(ds):
      if not re.search(args.match,case):continue
      cmd=['temp/hidden',path,width,count,case,args.size,args.delay,args.mask,args.pack,args.seed,args.profile,int(args.fixed_drain),args.warmup,args.bim,int(args.hidden_base)]
      r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
      if r.returncode:raise ValueError((cmd,r.stderr[-1200:]))
      lines=r.stdout.strip().splitlines()
      assert len(lines)==args.mask.bit_count()*args.pack.bit_count()
      cal=[z[4:] for z in r.stderr.splitlines() if z.startswith('CAL,')]
      assert len(cal)==len(lines),(cal,lines)
      rts=[z[6:] for z in r.stderr.splitlines() if z.startswith('ROUTE,')]
      assert len(rts)==len(lines)
      routes.write('\n'.join(rts)+'\n');routes.flush()
      stats.write('\n'.join(cal)+'\n');stats.flush()
      fp.write(r.stdout);fp.flush();print(ds,case,*[int(l.split(',')[12]) for l in lines],flush=True)
if __name__=='__main__':main()
