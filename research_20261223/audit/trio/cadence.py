from pathlib import Path
s=Path('add.cc').read_text()
def edit(a,b):
    assert s.count(a)==1
    return s.replace(a,b)
s=edit('constexpr int offsets[]={1,8,16};','constexpr int offsets[]={1,8};')
s=edit('constexpr int clients[]={0,1,2,3,4,5};','constexpr int clients[]={1,3,5,7,9,11,13,15};')
s=edit('constexpr int servers[]={0,1,2,3};','constexpr int servers[]={0,2,3};')
s=edit('constexpr int which=variant/2;', '''constexpr int which=(variant/2)%3;''')
s=edit('  U now=R(*ack).load(memory_order_acquire);first+=now==seq;\n  while(now!=seq)now=R(*ack).load(memory_order_acquire);','''  U now;
  if constexpr(variant<6) {
   now=R(*ack).load(memory_order_acquire);first+=now==seq;
   while(now!=seq)now=R(*ack).load(memory_order_acquire);
  } else if constexpr (variant==13) {
   now=R(*ack).load(memory_order_acquire);first+=now==seq;
   while(now!=seq)now=R(*ack).load(memory_order_acquire);
   asm volatile("" : "+r"(now));    // negative control, may still reuse seq
  } else {
   U count=0;
   asm volatile("1: ldapr %0,[%2]\\n add %1,%1,#1\\n cmp %0,%3\\n b.ne 1b"
                :"=&r"(now),"+&r"(count):"r"(ack),"r"(seq):"memory","cc");
   first+=count==1;
  }''')
s=edit('U val=R(*p.payload).load(memory_order_acquire);','U val=R(*(variant==11?route(p.payload,now):p.payload)).load(memory_order_acquire);')
# 7,9,11 explicit reply; 13 C++ forced value after comparison; 15 DONE duplicate replaced with variant17
s=edit('constexpr int clients[]={1,3,5,7,9,11,13,15};','constexpr int clients[]={1,3,5,7,9,11,13,17};')
s=edit('constexpr int clients[]={1,3,5,7,9,11,13,17};','constexpr int clients[]={1,3,5,7,9,11,13,17,19};')
s=edit('checksum+=now;\n   last=now;', 'checksum+=now;\n   last=(variant==19?seq:now);')
s=edit('readers(make_index_sequence<6>{})','readers(make_index_sequence<20>{})')
Path('cadence.cc').write_text(s)
Path('runcadence.py').write_text(Path('runadds.py').read_text().replace('./add','./cadence').replace("f'a{seed}", "f'c{seed}").replace('2160','1620').replace('928331,114507','928331').replace("'8'","'6'").replace('8*1620','6*1620'))
Path('scorecadence.py').write_text(Path('scoreadds.py').read_text().replace("f'a{seed}", "f'c{seed}").replace('928331,114507','928331'))
