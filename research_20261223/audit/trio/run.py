import subprocess,time,pathlib
for seed in [418779,928331,114507]:
    t=time.monotonic()
    out=subprocess.run(['./pulse',str(seed),'8'],capture_output=True,timeout=23,check=True)
    assert out.stdout.count(b'\n')==1+8*2160
    pathlib.Path(f'p{seed}.csv').write_bytes(out.stdout)
    print(seed,time.monotonic()-t,flush=True)
