"""Implementation consistency controls for closed-loop B14 data."""
from hidden_factor import *
def exact(first,second,pairs,ignore=()):
 a,b=get(first),get(second)
 n=0
 for k in a:
    for u,v in pairs:
      x,y=a[k][u],b[k][v]
      assert set(x)==set(y)
      for f in x:
        if f not in ignore:assert x[f]==y[f],(k,u,v,f,x[f],y[f])
      n+=1
 print(first,second,'exact',n,'excluding',ignore)
if __name__=='__main__':
 exact('N','F',[('nr_hitsc','tv_hitsc')],('other',))
 exact('N','T',[('nr_skip','tv_skip')],('other',))
 exact('A','X',[(m,m) for m in ('tv_only','nr_hitsc','nr_skip')])
 exact('L0','A',[('low_none','nr_low')])
 exact('L1','A',[('coupled_none','nr_hitsc'),('coupled_full','nr_skip')])
 exact('B','B',[('assert_low','nr_low')])
 exact('B','X',[(m,m) for m in ('tv_only','nr_skip')])
 for label,subset in [('D',['raw_skip','raw_hit']),('G',None)]:
    mar,r=margin(label),routes(label)
    for k,w in mar.items():
       names=subset or list(w)
       assert len({w[m]['tage'] for m in names})==1
       for f in ['hit_train','hit_wrong_longest','hit_accepted','hit_writes','target_train','target_wrong_longest','target_accepted','target_writes']:
         assert len({r[k][m][f] for m in names})==1,(label,k,f)
    print(label,'equal TAGE miss/write counts',len(mar),len(names))
