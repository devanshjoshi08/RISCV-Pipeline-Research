import struct,mmap,collections,statistics
raw=struct.Struct('<Q8B6Q')
T=open('../scratch/eligible/gtrace_last_whiskey_3508192.trace','rb')
t=mmap.mmap(T.fileno(),0,access=mmap.ACCESS_READ)
site=0x1d92c8ea
for mode in [4,1,9]:
 a=collections.Counter();b=collections.Counter();lag=collections.defaultdict(list);L=0;v=[];ea,seen=collections.Counter(),set()
 for p,target,d,m,f,x,s,y,q,bad,pre,act,w,h,r in struct.iter_unpack('<QQQIIIIBBBBBBBB',open('../scratch/eligible/later/whiskey_%s.bp'%mode,'rb').read()):
    if m>=3500000:break
    if p==site:
       z=raw.unpack_from(t,64*(m-1));u=z[11]
       assert z[0]==site-4 and z[3]==25 and u
       if m>=2000000:
         a[y,u]+=1
         b[y,u in seen,x>f+96>=L]+=1
         lag[y].append(x-max(f,L))
         v.append((u,y,q,x>f+96>=L,x-L))
       seen.add(u)
    L=max(L,x)
 print(mode,len(v),len(a),sum(a.values()),[(k[0],hex(k[1]),l)for k,l in a.most_common(7)],b)
 print({y:[min(v),int(statistics.median(v)),max(v)]for y,v in lag.items()})
 sentinel=a.most_common(1)[0][0][1]
 print('mistakes',sum(y!=q for u,y,q,_,_ in v),'sentinel errors',sum(y!=(u==sentinel) for u,y,q,_,_ in v),'lag>96',sum(y!=(h<=96)for u,y,q,c,h in v))
 print('long delay by type',collections.Counter((y,u==sentinel,h>96,q)for u,y,q,c,h in v))
