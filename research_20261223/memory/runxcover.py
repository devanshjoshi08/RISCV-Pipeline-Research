import pathlib,subprocess,sys
print('kernel,ordering,order,checked,advanced,exact,raw,truth,minimum,maximum,rawpath,truepath,minpath,maxpath',flush=True)
for path in sys.argv[1:]:
 for truth in sorted(pathlib.Path(path).glob('*.truth')):
    name,ordering,_=truth.name.split('.')
    subprocess.run(['.build/xcover',str(truth.with_suffix('.zst')),str(truth),name,ordering],check=True)
