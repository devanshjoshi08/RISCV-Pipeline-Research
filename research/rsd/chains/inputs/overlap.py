"""Compare static instruction signatures. No prediction or scoring."""
import argparse, gzip, subprocess, sys, tempfile
from pathlib import Path
from extract import HERE,ROOT,GROUPS,check,digest,compile_reader,csvtext,rows

FIELDS=('prior_pc new_pc ambiguous_new shared_pc shared_pc_signature '
        'prior_runs new_runs same_start_runs any_start_runs covered_new_pc').split()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cbp',type=Path)
    p.add_argument('prior_a',type=Path)
    p.add_argument('prior_b',type=Path)
    p.add_argument('new',type=Path)
    p.add_argument('--emit',action='store_true')
    a=p.parse_args()
    manifests=[{r['group']:r for r in rows(path)}
               for path in (ROOT/'cbp-time/windows.csv',ROOT/'cbp-later/inputs.csv',HERE/'inputs.csv')]
    records=[]
    with tempfile.TemporaryDirectory() as t:
        prog=Path(t)/'compare'
        compile_reader(a.cbp.resolve(),prog,HERE/'overlap.cpp')
        for g in GROUPS:
            data=[path/(g+'.gz') for path in (a.prior_a,a.prior_b,a.new)]
            for d,m in zip(data,manifests,strict=True):
                check(digest(gzip.decompress(d.read_bytes()))==m[g]['record_sha256'],d)
            result=subprocess.run([prog,*data],capture_output=True,text=True,check=True)
            counts,=[s.split()[1:] for s in result.stdout.splitlines() if s.startswith('OVERLAP ')]
            row=dict(zip(FIELDS,map(int,counts),strict=True))
            check(row['new_pc']==int(manifests[2][g]['pc64']),g)
            check(row['shared_pc_signature']<=row['shared_pc']<=min(row['new_pc'],row['prior_pc']),g)
            check(row['same_start_runs']<=row['any_start_runs']<=row['new_runs'],g)
            check(row['covered_new_pc']+row['ambiguous_new']<=row['new_pc'],g)
            records.append(dict(group=g,**row))
    if a.emit:
        sys.stdout.write(csvtext(records))
    else:
        check(csvtext(records)==(HERE/'overlap.csv').read_text(),'static signatures changed')
        print('Verified static code comparison for all six groups.')


if __name__=='__main__':
    main()
