"""Generate the split-chain register controls from the first timing harness."""
from pathlib import Path
p=Path(__file__).parent
s=(p/'location.cc').read_text()
a=s.index('constexpr int delays')
b=s.index('        U delayed=token;')
c=s.index('        sum+=token;')
sources=['local','remote']
points=[0,8,24,40,56,64,80,112,144,176,208]
variants=[f'{name}_{t}'for name in sources for t in points]
offsets=[0,8,16,24,32,40,48,56,64,72,88,104,128,144,160,168,176,184,192,208,224,240,256]
s=s[:a]+f"""constexpr int delays[]={{{','.join(map(str,offsets))}}};
constexpr int stages[]={{{','.join(map(str,points))}}};
constexpr int npt=size(stages);
constexpr int ticks=size(delays);
constexpr const char *style[]={{{','.join('"' + v + '"'for v in variants)}}};
"""+s[s.index('constexpr int modes='):b].replace('if constexpr(m>=6)','if constexpr(m>=npt)')+r"""        U base,delayed=token;
        constexpr int a=stages[m%npt];
        asm volatile(".rept %c3\n add %0,%0,#1\n.endr\n"
                     "add %1,%2,%0,lsr #32\n"
                     ".rept %c4\n add %0,%0,#1\n.endr\n"
                     "sub %0,%0,#%c5\n"
                     "stlr %0,[%1]":"+&r"(delayed),"=&r"(base):"r"(ack),"i"(a),"i"(n),"i"(a+n):"memory");
"""+s[c:]
s=s.replace('struct Sample{int trial,idx;double latency;};','''static unsigned cpu(){U t;asm volatile("mrs %0, TPIDR_EL0":"=r"(t)::"memory");return t&0xfffff;}
struct Sample{int trial,idx;double latency;unsigned r0=0,r1=0,s0=0,s1=0;};''').replace('for(const auto&j:js)','for(auto&j:js)').replace('x+=funcs[k](p,ready,ack,z);','j.r0=cpu(); x+=funcs[k](p,ready,ack,z);j.r1=cpu();').replace('Clock::time_point start;', 'j.s0=cpu();Clock::time_point start;').replace('count()/reps;', 'count()/reps;j.s1=cpu();').replace('adds,ns"', 'adds,ns,r0,r1,s0,s1"').replace('%.5f','%.5f,%u,%u,%u,%u').replace('j.latency);','j.latency,j.r0,j.r1,j.s0,j.s1);')
(p/'timeline.cc').write_text(s)
