from paths import files
import sys,subprocess,os
print('window,tap,width,mode,attempt,blocked,backup,literal,shared,overflow,savings',flush=True)
for name,p in files(sys.argv[1:] or ('early',)):
 subprocess.run(['./occupancy',p,name,'1200000','200000','320','6','1'],check=True,env=dict(os.environ,SPARSE='1'))
