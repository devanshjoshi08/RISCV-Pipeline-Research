"""Count changed load dependencies by static pair and dynamic distance in Ligra."""
from ligra_test import *
from collections import Counter,defaultdict
import struct
def main():
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d)
        subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',ROOT/'correction/map.cc','-o',t/'mapper'],check=True)
        source(t)
        x=(t/'raw.trace').read_bytes();y=(t/'byte.trace').read_bytes()
        defs=[(0,0,0,0)]*256
        seen=Counter();ea=defaultdict(dict)
        fields=struct.Struct('<Q8B6Q')
        for n,z in enumerate(fields.iter_unpack(x)):
            pc=z[0];fallback=None
            raw=z[5:9];corr=y[n*64+12:n*64+16]
            if 150189<=n<1000000 and z[11]and tuple(corr)!=raw:
                for src,new in zip(raw,corr):
                    if src==new:continue
                    old=defs[src];v=defs[new]
                    key=(pc,v[0],src,new,n-v[1],bool(v[2]),z[3],z[4])
                    seen[key]+=1
                    if z[11] in ea[key]:ea[key][z[11]]+=1
                    else:ea[key][z[11]]=1
            for reg in z[3:5]:
                if reg:defs[reg]=(pc,n,z[11],z[9])
        print('consumer,producer,raw,corrected,distance,producer_load,dst0,dst1,count,distinct_addresses')
        for key,n in seen.most_common():
            print(hex(key[0]),hex(key[1]),*key[2:],n,len(ea[key]),sep=',')
if __name__=='__main__':main()
