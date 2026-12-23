#!/bin/sh
set -eu
echo 'name,level,raw,encoded,blocks,sequences,heads,maxgroup,written,extra,maxblock,maxstripe,big,stage'
for level in "$@";do
 for name in dickens osdb mozilla samba sao xml;do
   unzip -p work/silesia.zip "$name" | work/blind "$name" "$level" 8
 done
 cat ../select/cache/q.tokenizer.json | work/blind tokenizer "$level" 8
 zstd -dc ../../scratch/traces/spec26/708.sqlite_r.sp0.0-16.zstprefix 2>/dev/null | work/blind sql "$level" 8
done
