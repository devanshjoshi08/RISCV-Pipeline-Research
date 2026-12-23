from pathlib import Path
s=Path('m5gap.cc').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('1268527','377292')
sub('}while(seen!=i);','}while(uint32_t(seen)!=i);')
assert s.count('add %x0,%x2,%x0,lsr #32')==2
s=s.replace('add %x0,%x2,%x0,lsr #32',r'lsr %x0,%x0,#32\nadd %x0,%x2,%x0,lsl #7')
sub('p[128]=p[384]=0;', 'p[128]=0;for(int q=0;q<8;q++)p[384+q*16]=0;')
sub('atomic_ref<U> ready(p[128]),ack(p[384]);','atomic_ref<U> ready(p[128]);U prev=0;uint32_t rnd=6429+t;')
sub('while(ack.load(memory_order_acquire)!=i-1){}','while(atomic_ref<U>(p[384+16*(prev>>32)]).load(memory_order_acquire)!=prev){}')
sub('ready.store(i,memory_order_release);','rnd=1664525u*rnd+1013904223u;prev=(U(rnd>>29)<<32)|i;ready.store(prev,memory_order_release);')
sub('while(ack.load(memory_order_acquire)!=total){}','while(atomic_ref<U>(p[384+16*(prev>>32)]).load(memory_order_acquire)!=prev){}')
Path('m5gap_alt.cc').write_text(s)

