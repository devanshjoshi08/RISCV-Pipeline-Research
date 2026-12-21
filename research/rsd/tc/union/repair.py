"""Upsize actual overloaded internal gates only, rotate no weights or logic."""
import sys,os,json,subprocess,csv
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'synthesis'))
import whole
def cost():
    lib=whole.Library(Path('cells.lib'));seq=whole.Sequential(lib)
    seen=[]
    names=[]
    for name in ('family_serial','family_early'):
        cells=whole.load_design(name,'shell')
        nets=defaultdict(float)
        for c in cells['cells'].values():
            k=c['type'];con=c['connections']
            if k=='DFF_X1':nets[con['D'][0]]+=seq.dcap
            else:
                for pin,cap in lib.cell(k)[0].items():nets[con[pin][0]]+=cap
        fixes=[]
        for key,c in cells['cells'].items():
            k=c['type']
            if k=='DFF_X1':continue
            output=next(p for p in ('Z','ZN') if p in c['connections'])
            net=c['connections'][output][0]
            if nets[net]>lib.cell(k)[1]:
                variant=k.replace('_X1','_X2')
                assert variant!=k and lib.cell(variant)[1]>nets[net]
                fixes.append((key,variant));seen.append((name,key,k,variant,round(nets[net],5)))
        if not fixes:
            names.append(name);continue
        script='read_json '+name+'.json\n'
        for key,variant in fixes:
            script+=f'select -assert-count 1 shell/c:{key}\nchtype -set {variant} shell/c:{key}\n'
        dst=name+'_fixed'
        script+=f'stat -liberty cells.lib\nwrite_json {dst}.json\n'
        Path(dst+'.ys').write_text(script)
        with open(dst+'.log','w') as f:subprocess.run([os.environ['YOSYS'],'-Q','-s',dst+'.ys'],stdout=f,stderr=subprocess.STDOUT,check=True)
        new=whole.load_design(dst,'shell')
        assert new['cells'].keys()==cells['cells'].keys()
        for key,c in cells['cells'].items():
            z=new['cells'][key]
            assert z['connections']==c['connections'] and z['type']==dict(fixes).get(key,c['type'])
        names.append(dst)
    with open('upsized.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(('design','cell','before','after','load_fF'));w.writerows(seen)
    whole.TYPES=('raw_serial','phase_split','split12',*names)
    whole.main(Path.cwd(),True)
if __name__=='__main__':cost()
