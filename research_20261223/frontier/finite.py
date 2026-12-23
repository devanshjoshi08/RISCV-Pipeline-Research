from paths import files
import subprocess,sys,os
print('window,rob,width,cap,gshare,limited,strict,n,policy,extra,cycles,prfstall,iqstall,gprwrites,peak,branch_misses,opportunities,ok,literal,blocked,overflow',flush=True)
for name,p in files(sys.argv[1:] or ('early',)):
 subprocess.run(['./finite',p,name,os.getenv('N','400000'),os.getenv('WARM','100000'),os.getenv('ROB','320'),'6',os.getenv('BRANCH','1'),os.getenv('STRICT','0'),*os.getenv('CAPS','128 192 224').split()],check=True)
