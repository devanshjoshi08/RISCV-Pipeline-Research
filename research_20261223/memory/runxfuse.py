import pathlib,subprocess,sys
print('kernel,n,scope,alu,checked,ambiguous,eligible,rmw,excluded,all,best,truth,worst,earlier,actual,required',flush=True)
for path in sys.argv[1:]:
 for truth in sorted(pathlib.Path(path).glob('*.fuse')):
    subprocess.run(['.build/xfuse',str(truth.with_suffix('.0.zst')),str(truth),truth.stem],check=True)
