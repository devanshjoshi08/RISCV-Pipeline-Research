#pragma once
typedef long time_t;
struct tm { int tm_year,tm_mon,tm_mday,tm_hour,tm_min,tm_sec; };
struct timespec { time_t tv_sec; long tv_nsec; };
time_t timegm(struct tm *);
