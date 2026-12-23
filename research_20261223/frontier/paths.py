from pathlib import Path
import hashlib,csv,sys,subprocess,os
ROOT=Path(__file__).resolve().parents[2]
ORIGIN=ROOT.parent/'RISCV-TC/research/rsd'
groups={'early':('cbp-time/windows.csv','rsd-cbptime.nDB1RNE5'),'later':('cbp-later/inputs.csv','rsd-cbptime-later.dLMpwvGK'),'second':('chains/inputs/inputs.csv','cbp-chains.w19m1wiB')}
def files(order=('early','later','second')):
 for split in order:
  csvname,dr=groups[split]
  folder=Path(os.getenv('CBP_'+split.upper(),'/tmp/'+dr+'/windows'))
  for row in csv.DictReader((ORIGIN/csvname).open()):
   p=folder/(row['group']+'.gz')
   assert hashlib.sha256(p.read_bytes()).hexdigest()==row['input_sha256'],p
   yield split+'_'+row['group'],p
if __name__=='__main__':
 print('window,records,all,loads,known,sites,gaps,uninit,noops,size,n,last,stride,last4only,addrnew,regalias,regaffine,mem,zero,residual,effaddr,affine,affine16,rename,recent32,uniqueaffine,uniqueaffine16',flush=True)
 for name,p in files(sys.argv[1:] or ('early','later','second')):
  subprocess.run(['./first',p,name,'400000'],check=True)
