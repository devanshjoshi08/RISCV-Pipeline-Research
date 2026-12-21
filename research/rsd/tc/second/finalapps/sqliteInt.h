#pragma once
#define SQLITE_AMALGAMATION
#define SQLITE_OMIT_UTF16
#define SQLITE_EMPTY 16
typedef unsigned char u8;
typedef uint64_t u64;
typedef int64_t i64;
typedef i64 sqlite3_int64;
static inline int IdChar(unsigned c) {
    return (c>='a'&&c<='z') || (c>='A'&&c<='Z') || (c>='0'&&c<='9') || c=='_' || c=='$';
}
static inline int sqlite3Isspace(int c) {return c==' ' || (c>=9 && c<=13);}
static inline int lower(unsigned c) { return c>='A' && c<='Z' ? c+32 : c; }
static inline int sqlite3StrNICmp(const char *a,const char *b,int n) {
    while(n--) { int d=lower(*a++)-lower(*b++); if (d) return d; }
    return 0;
}
