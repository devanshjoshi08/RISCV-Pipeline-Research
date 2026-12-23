#!/usr/bin/env python3
"""Targeted counterexamples against disjoint time slices and modeling assumptions."""
from run import cases,base,subprocess,time
keys={'GMS-gms.triangle_count.soc','Ligra-ligra_Triangle.com','GMS-gms.k_clique_star_list.soc',
      '600.perlbench_s-210B','602.gcc_s-734B','605.mcf_s-472B','623.xalancbmk_s-165B',
      '627.cam4_s-573B','644.nab_s-12459B','657.xz_s-2302B'}
if __name__=='__main__':
    start=time.monotonic()
    for label,args in [('late',[1850000,1000000]),('zero',[1000000,150000,1,2]),('short',[1000000,150000,1,3]),('nosp',[1000000,150000,0]),('fast',[1000000,150000,1,0,6]),('slow',[1000000,150000,1,0,20])]:
        dest=base/f'hold_{label}.csv';tmp=dest.with_suffix('.csv.tmp')
        h=None;seen=set()
        with tmp.open('w') as f:
            for suite in ['graph','spec17']:
                for p,n in cases(suite):
                    if n not in keys:continue
                    seen.add(n)
                    res=subprocess.run([base/'choices',p,n,suite,*map(str,args)],check=True,capture_output=True,text=True)
                    header,rows=res.stdout.split('\n',1)
                    if not h:h=header;print(h,file=f)
                    assert h==header and rows.strip()
                    f.write(rows)
            assert seen==keys,(seen,keys-seen)
        tmp.replace(dest)
        print(round(time.monotonic()-start,2),label,flush=True)
