"""Regenerate CBP trace-side counters from two directories of gzipped windows."""
import csv, gzip, hashlib, os, subprocess, sys, tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
rsd=base.parents[1]
cols=['group','category','back_sites','pcs','pcs_taken','pcs_multitarget','first_255']
for epoch in ('warm','test'):
    cols.extend(epoch+'_'+s for s in ('n','nt','back','seen_nt_back','unknown_nt','stock_255','seen_255'))
for p in ('2','12'):
    cols.extend('p'+p+'_'+s for s in ('full','changed','marker','age','saturated'))
if not __debug__ or len(sys.argv)!=3:
    raise SystemExit('usage: python3 windows.py /first/windows /later/windows')
with tempfile.TemporaryDirectory() as tmp:
    parser=Path(tmp)/'parse'
    subprocess.run([os.getenv('CXX','c++'),'-std=c++17','-O3','-Wall','-Wextra','-Werror',base/'parse.cc','-o',parser],check=True)
    print(','.join(cols))
    for file,group,src in zip(('cbp-time/windows.csv','cbp-later/inputs.csv'),'ab',sys.argv[1:]):
        for r in csv.DictReader((rsd/file).open()):
            data=gzip.decompress((Path(src)/(r['group']+'.gz')).read_bytes())
            assert hashlib.sha256(data).hexdigest()==r['record_sha256']
            row=subprocess.check_output([parser],input=data).decode().strip()
            assert len(row.split(','))==len(cols)-2
            print(group,r['group'],row,sep=',',flush=True)
