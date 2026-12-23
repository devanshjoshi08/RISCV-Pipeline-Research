from probe import *
import sys
def minimal(T,n):
 def binary(i):return (i,T-i)
 for c in [*range(1,T),0,T]:
  def q(x):return binary(c)
  for v in product(range(T+1),repeat=3):
   def p(x):return binary(v[0] if not x else v[1+x[-1]])
   result=brute(q,p,n,n)
   if result[0]:
    print('constant q first-order',T,n,c,v,result,flush=True);return
 for c in [*range(1,T),0,T]:
  def q(x):return binary(c)
  for v in product(range(T+1),repeat=2*n-1):
   def p(x):return binary(v[0] if not x else v[2*len(x)-1+x[-1]])
   result=brute(q,p,n,n)
   if result[0]:
    print('constant q time-varying markov',T,n,c,v,result,flush=True);return
 print('clean',T,n,flush=True)
for T,n in [(2,3),(3,3),(4,3),(2,4),(3,4),(4,4)]:minimal(T,n)
