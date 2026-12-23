from returns_run import *
def run(ds):
  root=EX/'scratch/traces'/ds
  manifest='gtrace_last' if ds=='gtrace_last' else ds+'_prefix'
  data={r['name']:r for r in csv.DictReader((EX/f'inputs/{manifest}.csv').open())}
  total=Counter()
  sites='return-sites-'+ds+'.csv'
  with open(sites,'w') as out:print('case,pc,n,targets,watched,proof,bad',file=out)
  with open('return-witness-'+ds+'.csv','w') as f:
    for name,path,width,count in inputs(ds):
       r=data[name];raw=root/r['path']
       assert width==64 and sha(raw)==r['sha256']
       text=subprocess.check_output(['temp/return_witness',path,raw,str(count),name,sites],text=True)
       row=next(csv.DictReader(text.splitlines()));row.pop('case')
       if not total:print(text.splitlines()[0],file=f)
       print(text.splitlines()[1],file=f)
       a=Counter({k:int(v) for k,v in row.items()});total.update(a)
       assert a['raw_err']-a['core_err']==a['core_gain']-a['core_hurt']
  print(ds,dict(total),flush=True)
if __name__=='__main__':
 subprocess.run(['c++','-std=c++20','-O3','return_witness.cc','-lz','-o','temp/return_witness'],check=True)
 for ds in sys.argv[1:]:run(ds)
