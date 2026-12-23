#!/bin/sh
set -eu
echo 'name,level,raw,encoded,blocks,sequences,width,stream,guard,peak,maxextra'
for level in "$@";do
 for name in dickens osdb mozilla samba sao xml;do
   unzip -p work/silesia.zip "$name" | work/strip "$name" "$level" 8
 done
 cat ../select/cache/q.tokenizer.json | work/strip tokenizer "$level" 8
 zstd -dc ../../scratch/traces/spec26/708.sqlite_r.sp0.0-16.zstprefix 2>/dev/null | work/strip sql "$level" 8
done
