#include "fixture.h"
#include "minmea.h"
int32_t answer[COUNT*12];
static int ok;
void benchmark(void) {
    ok = 0;
    const char *p = (const char*)source;
    for (int i=0; i<COUNT; ++i) {
        struct minmea_sentence_rmc f;
        if (minmea_sentence_id(p,true) != MINMEA_SENTENCE_RMC || !minmea_parse_rmc(&f,p)) return;
        if (f.latitude.scale != 1000 || f.longitude.scale != 1000 || f.speed.scale != 10 ||
            f.course.scale != 10 || f.variation.scale != 10) return;
        int32_t fields[12] = {f.time.hours,f.time.minutes,f.time.seconds,f.valid,
                              f.latitude.value,f.longitude.value,f.speed.value,f.course.value,
                              f.date.day,f.date.month,f.date.year,f.variation.value};
        memcpy(answer+i*12,fields,sizeof fields);
        p += strlen(p)+1;
    }
    ok = p == (const char*)source + sizeof source;
}
int verify(void) { return ok && !memcmp(answer,expected,sizeof answer); }
