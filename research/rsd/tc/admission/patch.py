"""Install a service-only admission rule in a disposable RSD build."""
from pathlib import Path
def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
f=Path('direction.cpp')
s=f.read_text()
s=replace(s,'#include "tage.hpp"',r'''#include <cstdlib>
#include <cstdint>
static const int rule = std::atoi(std::getenv("EXIT_TRAIN") ? std::getenv("EXIT_TRAIN") : "0");
static unsigned events,exceptions,skips,protected_alt;
static bool is_exit(std::uint32_t h, bool y) {
    ++events;
    if (!rule) return false;
    if (rule != 30 && rule != 38) std::abort();
    const unsigned d = h ^ (h >> 12);
    const bool literal = !(d & 0x1ffffu);
    const bool extended = rule==38 && !(d & 1023u) && !(((h>>29)^(h>>5))&1u);
    bool yes = (literal || extended) && (y != bool((h>>11)&1u));
    exceptions += yes;
    return yes;
}
#include "tage.hpp"''')
s=replace(s,'extern "C" void e22_report(){',r'''extern "C" void e22_report(){
    std::printf("EXIT_TRAIN %d %u %u %u %u\n",rule,events,exceptions,skips,protected_alt);''')
f.write_text(s)
for name in ('tage','reduced','hyst'):
    f=Path(name+'.hpp')
    s=f.read_text()
    s=replace(s,'        if (q.hit < 0) {','''        const bool exit_event = is_exit(U32(history),taken);
        const bool direct = exit_event && q.hit < 3 && q.prediction != taken && q.provider != taken;
        if (direct) {
            ++skips;
        } else if (q.hit < 0) {''')
    s=replace(s,'            if (!main.useful) {','''            if (!main.useful && q.hit==3 && exit_event) {
                ++protected_alt;
            } else if (!main.useful) {''')
    s=replace(s,'            allocate(q, taken);','''        {
            Probe target = q;
            if (direct) target.hit=2;  // one available bank, no short victim
            allocate(target,taken);
        }''')
    f.write_text(s)
