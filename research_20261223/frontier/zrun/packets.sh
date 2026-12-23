#!/bin/sh
set -eu
echo 'name,level,raw,encoded,blocks,sequences,width,mode,power,penalty,policy,depth,tags,written,pending,deferred,base,stage,serial,repair,checks,retries,cursorbits,init,speed,total_speed'
for level in "$@";do
 for name in dickens osdb mozilla samba sao xml;do
   unzip -p work/silesia.zip "$name" | work/packets "$name" "$level" 8
 done
 cat ../select/cache/q.tokenizer.json | work/packets tokenizer "$level" 8
 zstd -dc ../../scratch/traces/spec26/708.sqlite_r.sp0.0-16.zstprefix 2>/dev/null | work/packets sql "$level" 8
done
