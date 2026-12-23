from simref import *
from stage import stage
import sys
cols='name split logage kind n base nt target_base uniform uniformcold majority last known knownmono first_seen seen_wrong cal knowncal knownmaj'
if __name__=='__main__':
 exe=stage('age')
 for dataset in sys.argv[1:]:
  if dataset.startswith('-'): continue
  file=ROOT/(dataset+'-age.csv')
  with file.open('w') as fo:
   fo.write(','.join(cols.split())+'\n')
   for case,path,width,count,signature,total in cases(dataset):
    data=subprocess.check_output([exe,path,str(width),str(count),'64','0',case],text=True)
    fo.write(data);fo.flush()
    print(case,len(data),flush=True)
