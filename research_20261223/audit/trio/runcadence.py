import subprocess,time,pathlib
for seed in [418779,928331]:
    t=time.monotonic()
    out=subprocess.run(['./cadence',str(seed),'6'],capture_output=True,timeout=23,check=True)
    assert out.stdout.count(b'\n')==1+6*1620
    pathlib.Path(f'c{seed}.csv').write_bytes(out.stdout)
    print(seed,time.monotonic()-t,flush=True)
