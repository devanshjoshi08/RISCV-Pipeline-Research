#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define BUFFER __attribute__((section(".scratch"), aligned(16)))
void *malloc(size_t);
void free(void *);
size_t strnlen(const char *,size_t);
int strcmp(const char *,const char *);
int strncmp(const char *,const char *,size_t);
char *strstr(const char *,const char *);
size_t strspn(const char *,const char *);
char *strchr(const char *,int);
int isalpha(int);
int isalnum(int);
int printf(const char *,...);
int snprintf(char *,size_t,const char *,...);
long long strtoll(const char *,char **,int);
double strtod(const char *,char **);
size_t fread(void *,size_t,size_t,FILE *);
int ferror(FILE *);
int feof(FILE *);
char *strerror(int);
