from compiled import *
ROOT=Path('.')
def shader(name,inputs,outputs):
 return mx.fast.metal_kernel(name='mg_'+name,input_names=inputs.split(),output_names=outputs.split(),header=Path('core.metal').read_text(),source=Path(name+'.metal').read_text(),compile_options={'math_mode':'safe'})
order=np.fromfile('work/hierarchy',dtype='<i4').reshape(H,V)
axis=mx.array(np.concatenate([order,order.argsort(axis=-1)],axis=-1).astype('u2'))
mx.eval(axis)
resolve=shader('resolve','state previous target tape axis','heads tree')
update=shader('update','state target chosen refresh tape noise','inputs next')
def wave(state,previous,target,tape,noise,mode,kind):
 heads,tree=resolve(inputs=[state,previous,target,tape,axis],template=[('stride',tape.shape[-1]),('method',mode)],grid=(1024,1,1),threadgroup=(256,1,1),output_shapes=[(4,H),(4,H)],output_dtypes=[mx.int32,mx.int32])
 chosen=heads if mode==0 else tree
 refresh=heads if kind==0 else tree
 inp,nxt=update(inputs=[state,target,chosen,refresh,tape,noise],template=[('style',kind),('stride',tape.shape[-1])],grid=(1024,1,1),threadgroup=(1024,1,1),output_shapes=[(4,H),(48,)],output_dtypes=[mx.int32,mx.int32])
 return inp,nxt,heads,tree
def simple():
 cdf=np.broadcast_to(np.arange(1,V+1,dtype=np.int32)*8192,(4,H,V)).copy()
 a=np.zeros(48,np.int32);a[3]=32
 data=np.random.default_rng(1).integers(1<<32,size=(32,4,64),dtype=np.uint32)
 c=mx.array(cdf)
 out=wave(mx.array(a),c,c,mx.array(data),mx.zeros((1,)),1,0)
 mx.eval(out);print(np.asarray(out[1]))
if __name__=='__main__':simple()
