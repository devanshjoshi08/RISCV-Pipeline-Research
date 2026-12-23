import pathlib,sys,subprocess
p=pathlib.Path(sys.argv[1])
print('kernel,ordering,order,samples,overlap,duplicates,empty,badaddr,badsource,missing,exact',flush=True)
for truth in sorted(p.glob('*.truth')):
    name,ordering,_=truth.name.split('.')
    subprocess.run(['.build/xedge',str(truth.with_suffix('.zst')),str(truth),name,ordering],check=True)
