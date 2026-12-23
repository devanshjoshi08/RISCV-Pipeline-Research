from returns_run import *
import struct,collections
def sample(ds,name):
 row=next(r for r in csv.DictReader((EX/'frontend'/(ds+'_census.csv')).open()) if r['name']==name)
 path=EX/'scratch/edges'/ds/(name+'.edge')
 warm=int(row['instructions'])//3
 slots=[0]*32;top=0;events={};seen=set();last=collections.deque(maxlen=9)
 labels=['J','I','B','C','D','R','O','-']
 for pc,nxt,start,i,k,t,br in struct.iter_unpack('<QQQIBBBx',path.read_bytes()):
    if k in (3,4):
       seen.add(pc);slots[top]=pc;top=(top+1)&31
    elif k==5:
       top=(top-1)&31;orig=slots[top]
       if i>=warm:
          q=events.setdefault(pc,[Counter(),Counter(),Counter(),Counter(),Counter(),[]])
          q[0][nxt]+=1
          if not (orig<nxt<=orig+15):
             q[1][nxt]+=1;q[2][orig]+=1
             q[3][any(nxt-d in seen for d in range(1,16))]+=1
             if last:q[4][last[-1][0]]+=1
             if len(q[5])<2:q[5].append((i,hex(nxt),[(labels[z[2]],hex(z[0])[-7:],i-z[1]) for z in last]))
    if t:last.append((pc,i,k))
 print(ds,name)
 for pc,q in sorted(events.items(),key=lambda r:-sum(r[1][1].values()))[:10]:
    print(hex(pc),sum(q[0].values()),sum(q[1].values()),'dst',len(q[0]),'miss dst',len(q[1]),'top',len(q[2]),'from',len(q[4]),'prior legal',q[3][True],q[5][:1])
if __name__=='__main__':
 for arg in sys.argv[1:]:sample(*arg.split('/'))
