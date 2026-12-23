"""Nine-head specialization of the checked eight-head ranked-ticket code."""
from pathlib import Path
import mlx.core as mx
H,V,WIDTH=9,1024,4
BASE=16
RANK=BASE+H*WIDTH
OUT=RANK+H*WIDTH
TICKET=1<<24
def read(name):return Path(name).read_text()
def ranker_source():
 s=read('rank.inc')
 s=s.replace('2^192','2^216').replace('96x96','120x96')
 s=s.replace('k*64','k*32').replace('k*32+64','k*32+32').replace('2048','1024')
 s=s.replace('RankNode v[16]','RankNode v[18]').replace('i=8;i<16','i=9;i<18').replace('i>=8','i>=9').replace('i-8','i-9').replace('i=7;i>0','i=8;i>0')
 s=s.replace('ticks<57','ticks<65').replace('seven nontrivial','eight nontrivial').replace('1+4*14','1+4*16')
 return s
def resolve_source():
 s=read('integer.metal').replace('256','288').replace('2048','1024')
 s=s.replace('lane*64','lane*32').replace('base+64','base+32')
 s=s.replace('row*8','row*9').replace('state[48','state[52')
 s=s.replace('prior[8]','prior[9]').replace('ids[8]','ids[9]').replace('inrank[8]','inrank[9]')
 s=s.replace('j<8;j++){','j<9;j++){').replace('j<8;j++)coupled','j<9;j++)coupled')
 s=s.replace('j<8;j++)status','j<9;j++)status').replace('k<8;k++){','k<9;k++){').replace('status[row*9+7]=ticks;','status[row*9+7]=ticks;status[row*9+8]=0;')
 return s
def update_source():
 s=read('integer_update.metal')
 s=s.replace('idx/8','idx/9').replace('idx%8','idx%9').replace('*8','*9').replace('status[8*','status[9*')
 s=s.replace('b<8','b<9').replace('j<8','j<9').replace('k<8','k<9')
 s=s.replace('j+=32','j+=36').replace('80+','88+').replace('48+','52+')
 s=s.replace('u[8+h]','u[16+h]').replace('*2048','*1024').replace(':2048',':1025')
 return s
base=read('core.metal').split('inline float coin')[0].replace('step=1024','step=512')
prelude=base+'\n#define TH thread\n#define TG threadgroup\n#define DEV device\n#define CLZ(x) metal::clz(x)\n'+ranker_source()
ranker=mx.fast.metal_kernel(name='rankedNine',input_names=['state','previous','target','tape'],output_names=['heads','ranks','coupled','status'],source=resolve_source(),header=prelude)
step=mx.fast.metal_kernel(name='stepNine',input_names=['state','target','chosen','heads','ranks','status','tape'],output_names=['inputs','next'],source=update_source(),header=base)
def advance(state,previous,target,tape,mode):
 heads,ranks,coupled,status=ranker(inputs=[state,previous,target,tape],template=[('joint',int(mode!=0))],grid=(1152,1,1),threadgroup=(288,1,1),output_shapes=[(4,H)]*4,output_dtypes=[mx.int32,mx.int32,mx.int32,mx.uint32])
 chosen=heads if mode==0 else coupled
 inp,nxt=step(inputs=[state,target,chosen,heads,ranks,status,tape],template=[('retain',int(mode!=2))],grid=(36,1,1),threadgroup=(36,1,1),output_shapes=[(4,H),(OUT+32*H,)],output_dtypes=[mx.int32,mx.int32])
 return inp,nxt,heads,ranks,coupled,status
