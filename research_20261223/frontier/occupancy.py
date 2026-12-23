from paths import files
import sys,subprocess
print('window,rob,width,gshare,n,cycles,gaps,loads,l1m,l2m,l3m,branchm,store_alias,mode,destinations,early,saved,mean,p99,peak,over128,atrpc_over128,mean_when_atrpc_over128',flush=True)
for name,p in files(sys.argv[1:] or ('early',)):
 for gshare in [1,0]:
  subprocess.run(['./occupancy',p,name,'1200000','200000','320','6',str(gshare)],check=True)
