import pathlib,subprocess,sys
print('kernel,n,mode,checked,excluded,bad,empty,eligible,exact,forced,all,best,truth,worst',flush=True)
for path in sys.argv[1:]:
 for truth in sorted(pathlib.Path(path).glob('*.fuse')):
    subprocess.run(['.build/xrestrict',str(truth.with_suffix('.0.zst')),str(truth),truth.stem],check=True)
