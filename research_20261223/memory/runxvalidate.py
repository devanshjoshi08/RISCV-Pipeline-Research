import pathlib,sys,subprocess
p=pathlib.Path(sys.argv[1])
print('kernel,ordering,mode,strict,n,stores,eligible,sites,dupe,known,wronglast,overlap,den,bad,falsemask,falsedata,missing,some,exact,source,bias,errors,spbad,noise',flush=True)
for truth in sorted(p.glob('*.truth')):
    name,ordering,_=truth.name.split('.')
    subprocess.run(['.build/xvalidate',str(truth.with_suffix('.zst')),str(truth),name,ordering],check=True)
