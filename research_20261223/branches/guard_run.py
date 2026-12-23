from simref import *
def main():
 exe=ROOT/'temp/guard'
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wno-sign-compare','-I'+os.getenv('HOMEBREW_PREFIX','/opt/homebrew')+'/include','guard.cc','-L'+os.getenv('HOMEBREW_PREFIX','/opt/homebrew')+'/lib','-lz','-llzma','-lzstd','-o',exe],check=True)
 with (ROOT/'guard.csv').open('w') as out:
   print('trace,gen,seed,model,total,prior,miss,drift,alloc,write,blocked,overridden,separable',file=out)
   for r in csv.DictReader((EX/'audit/stream_hashes.csv').open()):
    name=r['trace']
    path=EX/'audit/pip_streams'/f'pip.{name}.policy2.bin'
    assert sha(path)==r['sha256']
    for row in subprocess.check_output([exe,path,name],text=True).splitlines():
       z=row.split(',')
       assert len(z)==13 and z[4]==r['roi_branches'],(row,r)
       print(row,file=out)
    out.flush()
    print(name,flush=True)
if __name__=='__main__':main()
