#pragma once
#include <stddef.h>
typedef struct tc_file FILE;
extern FILE *stdin;
#define EOF (-1)
int puts(const char *);
int putchar(int);
int fputc(int, FILE *);
char *fgets(char *, int, FILE *);
