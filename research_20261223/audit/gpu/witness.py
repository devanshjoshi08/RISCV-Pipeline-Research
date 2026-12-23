from gates import *
# All proposal heads point to the final token. One target head has two supported outcomes.
q=np.zeros((4,H,V),dtype='i');q[:,:,-1]=TICKET
p=q.copy();p[0,0,:-1]=TICKET//2-1
s=np.zeros(48,dtype='i');s[3]=1;s[16:]=V-1
t=np.zeros((4,64),dtype='u4')
a,b,c=measure(inputs=[mx.array(s),mx.array(q),mx.array(p),mx.array(t),axis],template=[('stride',64),('method',1)],grid=(1024,1,1),threadgroup=(256,1,1),output_shapes=[(4,H),(4,H),(4,32)],output_dtypes=[mx.int32]*3)
z=np.asarray(c)[0]
truth=Frac(TICKET//2+1,TICKET)
print("P(last)",truth,"heads",Frac(int(z[0]),M),"tree",Frac(int(z[24]),M))
print("absolute difference heads",float(abs(Frac(int(z[0]),M)-truth)),"tree",float(abs(Frac(int(z[24]),M)-truth)))
assert truth!=Frac(int(z[0]),M) and truth!=Frac(int(z[24]),M)
