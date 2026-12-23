from pair import *
def main():
    tmp=Path(os.getenv('CAUSAL_TMP',HERE.parent/'.build/causal')).resolve()
    cases={}
    for phase,filename in (('spec26','spec26_prefix.csv'),('spec26_phase2','spec26_phase2.csv')):
        for x in csv.DictReader((ROOT/'inputs'/filename).open()):
           assert x['name'] not in cases
           cases[x['name']]=(phase,x)
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-I'+home+'/include','-L'+home+'/lib',HERE/'causal.cpp','-lzstd','-lz','-o',tmp/'check'],check=True)
    print('case,tag,bw,floor,load,issued,memoryMismatch,young,shape,different,doneBeforeStore,useBeforeStore,useBeforeStoreUntracked,transfer,knownChange,doneBeforeSource,useBeforeSource,useBeforeData,useBeforeChangedSource,useBeforeChangedData,crossHitUseChanged,clash,clashEarly,clashUse,useEarlierStage,transfer64,change64',flush=True)
    if not sys.argv[1:]:
       for phase,filename in (('spec26','spec26_prefix.csv'),('spec26_phase2','spec26_phase2.csv')):
          for x in csv.DictReader((ROOT/'inputs'/filename).open()):
             p=ROOT/'scratch/traces'/phase/x['path'];assert digest(p)==x['sha256']
             subprocess.run([tmp/'check',p,'-','151000',x['name']+',-1,-1,-1'],check=True)
    for file in sys.argv[1:]:
       for x in csv.DictReader(open(file)):
          phase,r=cases[x['case']];p=ROOT/'scratch/traces'/phase/r['path'];assert digest(p)==r['sha256']
          case=('p2.' if phase.endswith('phase2') else '')+x['case'][:3]
          if 'causal' in x:case+='.'+x['causal']
          stamp=tmp/(case+'.'+'.'.join(x[k] for k in ('tag','bw','floor'))+'.gz')
          assert hashlib.sha256(gzip.decompress(stamp.read_bytes())).hexdigest()==x['stage_digest']
          subprocess.run([tmp/'check',p,stamp,x['first'],','.join(x[k] for k in ('case','tag','bw','floor'))],check=True)
if __name__=='__main__':main()
