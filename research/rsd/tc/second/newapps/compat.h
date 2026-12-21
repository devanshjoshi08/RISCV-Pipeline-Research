#pragma once
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
FILE *fopen(const char *, const char *);
int fclose(FILE *);
char *strchr(const char *, int);
void *malloc(size_t);
int abs(int);
long strtol(const char *, char **, int);
int ferror(FILE *);
