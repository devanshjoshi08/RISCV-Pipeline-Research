"""Check native decision frequencies in the retained 7-bit allocation records."""
from collections import Counter
import csv,gzip,sys
from pathlib import Path
from tape_trajectory import N
def main():
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('trace gate_calls gate_pass pass_alloc depth_calls depth_far parity_high parity_high_far age_spec age_spec_inc loop_calls loop_allow loop_way0 loop_way1 loop_way2 loop_way3'.split())
    for path in sorted(Path('rng_tapes').glob('*.stock.bin.gz')):
        raw=gzip.decompress(path.read_bytes())
        if len(raw)!=N:raise ValueError(path)
        z=Counter()
        for age,gate,depth,parity,way,allow in zip(*[raw[i::12]for i in [3,6,7,8,10,11]],strict=True):
            if age<128:z['age']+=1;z['age_inc']+=age%8==0
            if gate<128:
                z['gates']+=1
                if gate%32==0:z['pass']+=1;z['pass_alloc']+=depth<128
                elif depth<128:raise ValueError('allocation after rejected gate')
            if (depth<128)!=(parity<128)or (way<128)!=(allow<128):raise ValueError('unpaired site')
            if depth<128:
                z['depth']+=1;z['far']+=depth<32;z['parity']+=parity%2;z['farparity']+=(depth<32)and parity%2
            if way<128:
                z['loop']+=1
                if allow%4==0:z['allow']+=1;z[way%4]+=1
        out.writerow([path.name.split('.')[0]]+[z[k]for k in 'gates pass pass_alloc depth far parity farparity age age_inc loop allow'.split()]+[z[i]for i in range(4)])
if __name__=='__main__':main()
