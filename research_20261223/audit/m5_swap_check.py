from subprocess import check_output
def read(q):
 s=check_output(['otool','-tvV','m5_swap'+str(q)],text=True)
 return s[s.index('_m5_swap_0:'):].splitlines()
a,b=read(0),read(1)
assert len(a)==len(b)
diff=[(x,y) for x,y in zip(a,b) if x!=y]
print(len(diff),'changes of',len(a),'assembly lines')
print(*diff[:2])
assert len(diff)==32
for x,y in diff:
 assert x.split()[0]==y.split()[0]
 assert x.replace('x11,','x1,')==y.replace('x11,','x1,')
 assert 'and' in x
